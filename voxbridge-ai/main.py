"""
VoxBridge AI -- Backend Entry Point
Starts the FastAPI + WebSocket server with all components initialized.
"""

import os
import signal
import sys
import yaml
import uvicorn
from loguru import logger

# Ensure src is importable
sys.path.insert(0, os.path.dirname(__file__))


_REQUIRED_CONFIG_KEYS = [
    ("stt", "model"),
    ("stt", "device"),
    ("stt", "compute_type"),
    ("database", "path"),
    ("user", "default_name"),
    ("user", "language"),
]


def load_config(path: str = "config.yaml") -> dict:
    if not os.path.exists(path):
        print(
            f"ERROR: Configuration file '{path}' not found.\n"
            "Copy config.yaml.example to config.yaml and edit it before starting.",
            file=sys.stderr,
        )
        sys.exit(1)

    with open(path, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)

    if not isinstance(cfg, dict):
        print(f"ERROR: '{path}' is empty or not valid YAML.", file=sys.stderr)
        sys.exit(1)

    # Validate required keys
    missing = []
    for section, key in _REQUIRED_CONFIG_KEYS:
        if section not in cfg or key not in cfg[section]:
            missing.append(f"{section}.{key}")
    if missing:
        print(
            f"ERROR: Missing required config keys: {', '.join(missing)}\n"
            "Check config.yaml against the example file.",
            file=sys.stderr,
        )
        sys.exit(1)

    return cfg


def setup_logging(cfg: dict):
    log_cfg = cfg.get("logging", {})
    log_file = log_cfg.get("file", "logs/voxbridge.log")
    log_level = log_cfg.get("level", "INFO")
    os.makedirs(os.path.dirname(log_file), exist_ok=True)
    logger.remove()
    logger.add(sys.stderr, level=log_level, colorize=True,
               format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | {message}")
    logger.add(log_file, level="DEBUG", rotation="10 MB", retention="7 days")


def main():
    cfg = load_config()
    setup_logging(cfg)
    logger.info("VoxBridge AI backend starting...")

    # Initialize components
    from src.stt.transcriber import Transcriber
    from src.database.db_manager import DBManager

    transcriber = Transcriber(
        model_size=cfg["stt"]["model"],
        language=cfg["stt"].get("language"),
        device=cfg["stt"]["device"],
        compute_type=cfg["stt"]["compute_type"],
        models_dir="models",
    )

    db = DBManager(db_path=cfg["database"]["path"])
    user_id = db.get_or_create_default_user(
        name=cfg["user"]["default_name"],
        language=cfg["user"]["language"],
    )
    session_id = db.create_session(user_id, session_type="MIXED")
    logger.info(f"Session started: {session_id}")

    # Intent parser
    intent_parser = None
    try:
        from src.control.intent_parser import IntentParser
        intent_parser = IntentParser()
        logger.info("Intent parser loaded")
    except ImportError:
        logger.warning("Intent parser not yet implemented -- voice control disabled")
    except Exception as e:
        logger.warning(f"Intent parser failed to load ({e}) -- voice control disabled")

    # Therapy pipeline
    therapy_pipeline = None
    try:
        from src.therapy.pipeline import TherapyPipeline
        therapy_pipeline = TherapyPipeline(cfg=cfg)
        logger.info("Therapy pipeline loaded")
    except ImportError:
        logger.warning("Therapy pipeline not available -- therapy feedback disabled")
    except Exception as e:
        logger.warning(f"Therapy pipeline failed to load ({e}) -- therapy feedback disabled")

    # Exercise loader
    exercise_loader = None
    try:
        from src.training.exercise_loader import ExerciseLoader
        exercise_loader = ExerciseLoader()
        logger.info(f"Exercise loader ready ({exercise_loader.total_count} exercises)")
    except ImportError:
        logger.warning("Exercise loader not available")
    except Exception as e:
        logger.warning(f"Exercise loader failed to load ({e})")

    # Wire everything into the WebSocket server
    from src.api.websocket_server import app, init
    init(
        transcriber=transcriber,
        intent_parser=intent_parser,
        db_manager=db,
        therapy_pipeline=therapy_pipeline,
        exercise_loader=exercise_loader,
        user_id=user_id,
        session_id=session_id,
    )

    # Create temp dir for audio files
    os.makedirs("temp", exist_ok=True)

    api_cfg = cfg.get("api", {})
    host = api_cfg.get("host", "127.0.0.1")
    port = api_cfg.get("port", 8765)

    logger.info(f"Server running at ws://{host}:{port}/ws")
    logger.info("Frontend should connect to ws://127.0.0.1:8765/ws")

    def _shutdown(signum, frame):
        logger.info("Shutdown signal received -- closing session and database...")
        try:
            db.end_session(session_id)
        except Exception:
            pass
        db.close()
        sys.exit(0)

    signal.signal(signal.SIGINT, _shutdown)
    signal.signal(signal.SIGTERM, _shutdown)

    try:
        uvicorn.run(app, host=host, port=port, log_level="warning")
    finally:
        logger.info("Server stopped -- closing session and database...")
        try:
            db.end_session(session_id)
        except Exception:
            pass
        db.close()


if __name__ == "__main__":
    main()
