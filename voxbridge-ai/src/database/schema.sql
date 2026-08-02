-- VoxBridge AI -- SQLite Schema

CREATE TABLE IF NOT EXISTS users (
    id          TEXT PRIMARY KEY,
    name        TEXT NOT NULL,
    language    TEXT NOT NULL DEFAULT 'zh-TW',
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS sessions (
    id              TEXT PRIMARY KEY,
    user_id         TEXT NOT NULL,
    session_type    TEXT NOT NULL DEFAULT 'MIXED',   -- VOICE_CONTROL | TRAINING | MIXED
    started_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    ended_at        DATETIME,
    FOREIGN KEY(user_id) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS utterances (
    id                  TEXT PRIMARY KEY,
    session_id          TEXT NOT NULL,
    recognized_text     TEXT,
    reference_text      TEXT,               -- What they were supposed to say (therapy mode)
    command_matched     TEXT,               -- Which command was matched, if any
    command_executed    INTEGER DEFAULT 0,  -- 0 = no, 1 = yes
    whisper_language    TEXT,
    created_at          DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(session_id) REFERENCES sessions(id)
);

-- Tracks recurring phoneme/tone errors per user over time.
-- Rows are upserted: count is incremented on each recurrence.
CREATE TABLE IF NOT EXISTS phoneme_errors (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         TEXT NOT NULL,
    error_type      TEXT NOT NULL,      -- substitution | omission | tone_error
    expected        TEXT NOT NULL,      -- Expected phoneme/character/tone
    produced        TEXT,               -- What was actually produced (NULL = omission)
    context_word    TEXT,               -- The word in which the error occurred
    count           INTEGER DEFAULT 1,
    first_seen      DATETIME DEFAULT CURRENT_TIMESTAMP,
    last_seen       DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(user_id) REFERENCES users(id)
);

-- Basic lookup indexes
CREATE INDEX IF NOT EXISTS idx_phoneme_errors_user  ON phoneme_errors(user_id, error_type);
CREATE INDEX IF NOT EXISTS idx_utterances_session   ON utterances(session_id);
CREATE INDEX IF NOT EXISTS idx_sessions_user        ON sessions(user_id);

-- Composite index used by upsert_phoneme_error() to narrow the lookup
-- before the final "produced IS ?" check. A full UNIQUE index is not used
-- because SQLite treats each NULL as distinct, so it cannot deduplicate
-- omission rows (where produced IS NULL) via ON CONFLICT.
CREATE INDEX IF NOT EXISTS idx_phoneme_errors_upsert
    ON phoneme_errors(user_id, error_type, expected);
