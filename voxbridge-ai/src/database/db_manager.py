"""
Database manager -- all SQLite operations for VoxBridge AI.
Uses thread-local SQLite connections so that each thread (uvicorn worker,
run_in_executor thread) gets its own connection -- avoiding "ProgrammingError:
SQLite objects created in a thread can only be used in that same thread".
"""

import os
import sqlite3
import threading
import uuid
from datetime import datetime
from loguru import logger


class DBManager:
    def __init__(self, db_path: str = "data/database/voxbridge.db"):
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self._local = threading.local()
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        """Return a per-thread SQLite connection, creating it if necessary.

        WAL mode is enabled once per connection: it allows concurrent readers
        alongside a single writer, which suits uvicorn's thread-pool model.
        Foreign key enforcement is also enabled here since SQLite disables it
        by default.
        """
        conn = getattr(self._local, "conn", None)
        if conn is None:
            conn = sqlite3.connect(self.db_path, check_same_thread=False)
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA journal_mode=WAL")
            conn.execute("PRAGMA foreign_keys=ON")
            self._local.conn = conn
        return conn

    def _init_db(self):
        """Create tables from schema if they do not exist."""
        schema_path = os.path.join(os.path.dirname(__file__), "schema.sql")
        with open(schema_path, "r", encoding="utf-8") as f:
            schema = f.read()
        conn = self._connect()
        conn.executescript(schema)
        conn.commit()
        logger.info(f"Database ready: {self.db_path}")

    # ------------------------------------------------------------------
    # Users
    # ------------------------------------------------------------------

    def get_or_create_default_user(self, name: str = "User", language: str = "zh-TW") -> str:
        """Return the ID of the first user, creating one if none exists."""
        conn = self._connect()
        row = conn.execute("SELECT id FROM users LIMIT 1").fetchone()
        if row:
            return row["id"]
        user_id = str(uuid.uuid4())
        conn.execute(
            "INSERT INTO users (id, name, language) VALUES (?, ?, ?)",
            (user_id, name, language),
        )
        conn.commit()
        logger.info(f"Created default user: {user_id}")
        return user_id

    def get_user(self, user_id: str) -> dict | None:
        row = self._connect().execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        return dict(row) if row else None

    # ------------------------------------------------------------------
    # Sessions
    # ------------------------------------------------------------------

    def create_session(self, user_id: str, session_type: str = "MIXED") -> str:
        session_id = str(uuid.uuid4())
        conn = self._connect()
        conn.execute(
            "INSERT INTO sessions (id, user_id, session_type) VALUES (?, ?, ?)",
            (session_id, user_id, session_type),
        )
        conn.commit()
        return session_id

    def end_session(self, session_id: str):
        conn = self._connect()
        conn.execute(
            "UPDATE sessions SET ended_at = ? WHERE id = ?",
            (datetime.utcnow().isoformat(), session_id),
        )
        conn.commit()

    # ------------------------------------------------------------------
    # Utterances
    # ------------------------------------------------------------------

    def save_utterance(
        self,
        session_id: str,
        recognized_text: str,
        reference_text: str | None = None,
        command_matched: str | None = None,
        command_executed: bool = False,
        whisper_language: str | None = None,
    ) -> str:
        utterance_id = str(uuid.uuid4())
        conn = self._connect()
        conn.execute(
            """INSERT INTO utterances
               (id, session_id, recognized_text, reference_text,
                command_matched, command_executed, whisper_language)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (
                utterance_id,
                session_id,
                recognized_text,
                reference_text,
                command_matched,
                1 if command_executed else 0,
                whisper_language,
            ),
        )
        conn.commit()
        return utterance_id

    def get_recent_utterances(self, user_id: str, limit: int = 50) -> list[dict]:
        rows = self._connect().execute(
            """SELECT u.* FROM utterances u
               JOIN sessions s ON u.session_id = s.id
               WHERE s.user_id = ?
               ORDER BY u.created_at DESC LIMIT ?""",
            (user_id, limit),
        ).fetchall()
        return [dict(r) for r in rows]

    # ------------------------------------------------------------------
    # Phoneme Errors
    # ------------------------------------------------------------------

    def upsert_phoneme_error(
        self,
        user_id: str,
        error_type: str,
        expected: str,
        produced: str | None,
        context_word: str | None = None,
    ):
        """
        Increment error count if this pattern already exists for the user,
        otherwise insert a new row.

        The SELECT + conditional INSERT/UPDATE pattern is used intentionally
        because SQLite's ON CONFLICT cannot reliably deduplicate rows where
        'produced' is NULL (each NULL is treated as distinct in UNIQUE indexes).
        """
        conn = self._connect()
        existing = conn.execute(
            """SELECT id FROM phoneme_errors
               WHERE user_id = ? AND error_type = ? AND expected = ? AND produced IS ?""",
            (user_id, error_type, expected, produced),
        ).fetchone()

        now = datetime.utcnow().isoformat()
        if existing:
            conn.execute(
                "UPDATE phoneme_errors SET count = count + 1, last_seen = ? WHERE id = ?",
                (now, existing["id"]),
            )
        else:
            conn.execute(
                """INSERT INTO phoneme_errors
                   (user_id, error_type, expected, produced, context_word, last_seen)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (user_id, error_type, expected, produced, context_word, now),
            )
        conn.commit()

    def get_top_errors(self, user_id: str, limit: int = 10) -> list[dict]:
        """Return the most frequent phoneme errors for a user."""
        rows = self._connect().execute(
            """SELECT * FROM phoneme_errors WHERE user_id = ?
               ORDER BY count DESC LIMIT ?""",
            (user_id, limit),
        ).fetchall()
        return [dict(r) for r in rows]

    def get_progress_summary(self, user_id: str) -> dict:
        """Aggregate summary for the progress view."""
        conn = self._connect()

        total_sessions = conn.execute(
            "SELECT COUNT(*) as c FROM sessions WHERE user_id = ?", (user_id,)
        ).fetchone()["c"]

        total_utterances = conn.execute(
            """SELECT COUNT(*) as c FROM utterances u
               JOIN sessions s ON u.session_id = s.id WHERE s.user_id = ?""",
            (user_id,),
        ).fetchone()["c"]

        commands_executed = conn.execute(
            """SELECT COUNT(*) as c FROM utterances u
               JOIN sessions s ON u.session_id = s.id
               WHERE s.user_id = ? AND u.command_executed = 1""",
            (user_id,),
        ).fetchone()["c"]

        top_errors = self.get_top_errors(user_id, limit=5)

        # Total occurrences across all error rows (sum of counts)
        total_errors_row = conn.execute(
            "SELECT COALESCE(SUM(count), 0) as c FROM phoneme_errors WHERE user_id = ?",
            (user_id,),
        ).fetchone()
        total_errors = total_errors_row["c"] if total_errors_row else 0

        # Number of distinct error patterns recorded
        unique_error_patterns = conn.execute(
            "SELECT COUNT(*) as c FROM phoneme_errors WHERE user_id = ?",
            (user_id,),
        ).fetchone()["c"]

        return {
            # "session_count" matches the field name used by ProgressView
            "session_count":         total_sessions,
            "total_utterances":      total_utterances,
            "commands_executed":     commands_executed,
            "top_errors":            top_errors,
            "total_errors":          total_errors,
            "unique_error_patterns": unique_error_patterns,
        }

    def close(self):
        """Close the connection on the calling thread, if one is open."""
        conn = getattr(self._local, "conn", None)
        if conn:
            conn.close()
            self._local.conn = None
