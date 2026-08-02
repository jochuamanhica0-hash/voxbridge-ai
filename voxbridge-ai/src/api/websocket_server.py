"""
FastAPI WebSocket server -- the bridge between the Electron frontend and the Python backend.

Message protocol (JSON):
  Frontend -> Backend:
    { "type": "audio_ready", "path": "/tmp/audio_123.wav", "mode": "command" | "therapy" }
    { "type": "ping" }

  Backend -> Frontend:
    { "type": "transcription",  "text": "...", "words": [...], "language": "zh" }
    { "type": "command_result", "matched": "open_browser", "executed": true, "action": "..." }
    { "type": "therapy_feedback", "guidance": [...], "errors": [...] }
    { "type": "error",          "message": "..." }
    { "type": "pong" }
"""

import asyncio
import json
import os
import tempfile
from loguru import logger
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware

# avg_log_prob below this value indicates Whisper may be hallucinating.
# Typical good speech scores > -0.5; values below -1.0 are unreliable.
_LOW_QUALITY_THRESHOLD = -1.0

# Resolved absolute path of the temp directory -- used for path-traversal checks.
_TEMP_DIR_ABS: str = os.path.realpath("temp")


app = FastAPI(title="VoxBridge AI Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # localhost-only server; restrict if ever exposed externally
    allow_methods=["*"],
    allow_headers=["*"],
)

# Use app.state so components survive uvicorn's module reimport on Windows
app.state.transcriber = None
app.state.intent_parser = None
app.state.db_manager = None
app.state.therapy_pipeline = None
app.state.exercise_loader = None
app.state.user_id = None
app.state.session_id = None


def init(transcriber, intent_parser, db_manager, therapy_pipeline, exercise_loader, user_id, session_id):
    app.state.transcriber = transcriber
    app.state.intent_parser = intent_parser
    app.state.db_manager = db_manager
    app.state.therapy_pipeline = therapy_pipeline
    app.state.exercise_loader = exercise_loader
    app.state.user_id = user_id
    app.state.session_id = session_id


# ---------------------------------------------------------------------------
# REST endpoints
# ---------------------------------------------------------------------------

@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/api/status")
async def status():
    """Detailed component readiness check -- useful for frontend diagnostics."""
    transcriber = app.state.transcriber
    return {
        "status": "ok",
        "components": {
            "transcriber":      transcriber is not None,
            "model_loaded":     getattr(transcriber, "is_loaded", False),
            "intent_parser":    app.state.intent_parser is not None,
            "therapy_pipeline": app.state.therapy_pipeline is not None,
            "exercise_loader":  app.state.exercise_loader is not None,
            "db":               app.state.db_manager is not None,
        },
    }


@app.get("/api/progress/summary")
async def progress_summary():
    db = app.state.db_manager
    uid = app.state.user_id
    if db and uid:
        return db.get_progress_summary(uid)
    return {}


@app.get("/api/errors/top")
async def top_errors(limit: int = 10):
    db = app.state.db_manager
    uid = app.state.user_id
    if db and uid:
        return {"errors": db.get_top_errors(uid, limit=limit)}
    return {"errors": []}


@app.get("/api/exercises")
async def get_exercises(
    language: str = "zh",
    level: int = 1,
    commands_only: bool = False,
    limit: int = 10,
    shuffle: bool = True,
):
    el = app.state.exercise_loader
    if el:
        exercises = el.get_exercises(
            language=language,
            level=level,
            commands_only=commands_only,
            limit=limit,
            shuffle=shuffle,
        )
        return {"exercises": exercises, "total": len(exercises)}
    return {"exercises": [], "total": 0}


@app.get("/api/exercises/commands")
async def get_command_exercises(language: str = "zh", limit: int = 10):
    el = app.state.exercise_loader
    if el:
        exercises = el.get_command_exercises(language=language, limit=limit)
        return {"exercises": exercises, "total": len(exercises)}
    return {"exercises": [], "total": 0}


@app.get("/api/exercises/{exercise_id}")
async def get_exercise_by_id(exercise_id: str):
    """Fetch a single exercise by its ID."""
    el = app.state.exercise_loader
    if not el:
        raise HTTPException(status_code=503, detail="Exercise loader not available")
    exercise = el.get_by_id(exercise_id)
    if exercise is None:
        raise HTTPException(status_code=404, detail=f"Exercise '{exercise_id}' not found")
    return exercise


@app.post("/api/transcribe")
async def transcribe_audio(audio: UploadFile = File(...), mode: str = "command"):
    """
    Accept audio upload from the Electron frontend.
    mode: "command" (default) -- runs Path A only.
          "therapy" or "mixed" -- also runs Path B (therapy analysis).
    Frontend sends raw WAV (16kHz mono) -- no FFmpeg needed.
    """
    transcriber = app.state.transcriber
    if transcriber is None:
        return {"error": "Transcriber not initialized", "text": "", "command_result": None, "therapy": None}

    filename = audio.filename or ""
    ct = audio.content_type or ""
    if "webm" in ct or filename.endswith(".webm"):
        suffix = ".webm"
    elif "ogg" in ct or filename.endswith(".ogg"):
        suffix = ".ogg"
    else:
        suffix = ".wav"

    os.makedirs("temp", exist_ok=True)
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix, dir="temp") as f:
        content = await audio.read()
        f.write(content)
        tmp_path = f.name

    try:
        loop = asyncio.get_running_loop()
        result = await loop.run_in_executor(None, transcriber.transcribe, tmp_path)

        if result is None or not result.text:
            return {"text": "", "command_result": None, "therapy": None}

        if result.avg_log_prob < _LOW_QUALITY_THRESHOLD:
            logger.warning(
                f"Low-quality transcription (avg_log_prob={result.avg_log_prob:.3f}); "
                "possible hallucination -- skipping."
            )
            return {"text": "", "low_quality": True, "command_result": None, "therapy": None}

        text = result.text
        command_result = None
        therapy = None

        intent_parser = app.state.intent_parser
        if intent_parser:
            intent = await loop.run_in_executor(None, intent_parser.parse, text)
            if intent:
                try:
                    action_result = await loop.run_in_executor(None, intent_parser.execute, intent, text)
                    command_result = {
                        "action": intent["action"],
                        "controller": intent["controller"],
                        "result": action_result,
                    }
                except Exception as e:
                    command_result = {"action": intent["action"], "controller": intent["controller"], "error": str(e)}
            else:
                try:
                    from src.control.dictation_controller import DictationController
                    DictationController().dictate(text)
                    command_result = {"action": "dictation", "controller": "dictation", "result": f"Typed: {text}"}
                except Exception:
                    pass

        therapy_pipeline = app.state.therapy_pipeline
        if therapy_pipeline and mode in ("therapy", "mixed"):
            feedback = await loop.run_in_executor(
                None, therapy_pipeline.analyze, tmp_path, result, text
            )
            if feedback:
                therapy = feedback
                _persist_phoneme_errors(feedback)

        db = app.state.db_manager
        sid = app.state.session_id
        if db and sid:
            db.save_utterance(
                session_id=sid,
                recognized_text=text,
                reference_text=None,
                command_matched=command_result["action"] if command_result else None,
                command_executed=bool(command_result and "error" not in command_result),
                whisper_language=result.language,
            )

        return {
            "text": text,
            "language": result.language,
            "command_result": command_result,
            "therapy": therapy,
        }

    finally:
        try:
            os.unlink(tmp_path)
        except Exception:
            pass


# ---------------------------------------------------------------------------
# WebSocket endpoint
# ---------------------------------------------------------------------------

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    logger.info("WebSocket client connected")

    try:
        while True:
            raw = await websocket.receive_text()
            try:
                msg = json.loads(raw)
            except json.JSONDecodeError:
                await _send(websocket, {"type": "error", "message": "Invalid JSON"})
                continue

            msg_type = msg.get("type")

            if msg_type == "ping":
                await _send(websocket, {"type": "pong"})

            elif msg_type == "audio_ready":
                audio_path = msg.get("path")
                mode = msg.get("mode", "command")
                reference_text = msg.get("reference_text")

                if not audio_path:
                    await _send(websocket, {"type": "error", "message": "No audio path"})
                    continue

                resolved = os.path.realpath(audio_path)
                if not resolved.startswith(_TEMP_DIR_ABS + os.sep) and resolved != _TEMP_DIR_ABS:
                    logger.warning(f"Rejected audio path outside temp dir: {audio_path!r}")
                    await _send(websocket, {"type": "error", "message": "Invalid audio path"})
                    continue

                await _process_audio(websocket, audio_path, mode, reference_text)

            else:
                await _send(websocket, {"type": "error", "message": f"Unknown message type: {msg_type}"})

    except WebSocketDisconnect:
        logger.info("WebSocket client disconnected")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")


async def _process_audio(
    websocket: WebSocket,
    audio_path: str,
    mode: str,
    reference_text: str | None,
):
    transcriber = app.state.transcriber
    if transcriber is None:
        await _send(websocket, {"type": "error", "message": "Transcriber not initialized"})
        return
    loop = asyncio.get_running_loop()
    result = await loop.run_in_executor(None, transcriber.transcribe, audio_path)

    if result is None or not result.text:
        await _send(websocket, {"type": "error", "message": "Could not understand speech. Please try again."})
        return

    if result.avg_log_prob < _LOW_QUALITY_THRESHOLD:
        logger.warning(
            f"Low-quality transcription (avg_log_prob={result.avg_log_prob:.3f}); "
            "possible hallucination -- skipping."
        )
        await _send(websocket, {
            "type": "error",
            "message": "Audio quality too low to process. Please speak clearly and try again.",
            "low_quality": True,
        })
        return

    await _send(websocket, {
        "type": "transcription",
        "text": result.text,
        "words": [{"word": w.word, "start": w.start, "end": w.end, "probability": w.probability}
                  for w in result.words],
        "language": result.language,
    })

    command_matched = None
    command_executed = False

    intent_parser = app.state.intent_parser
    if intent_parser and mode in ("command", "mixed"):
        intent = await loop.run_in_executor(None, intent_parser.parse, result.text)

        if intent:
            command_matched = intent["action"]
            try:
                action_result = await loop.run_in_executor(None, intent_parser.execute, intent, result.text)
                command_executed = True
                await _send(websocket, {
                    "type": "command_result",
                    "matched": command_matched,
                    "executed": True,
                    "action": action_result or command_matched,
                })
            except Exception as e:
                logger.error(f"Command execution failed: {e}")
                await _send(websocket, {
                    "type": "command_result",
                    "matched": command_matched,
                    "executed": False,
                    "action": str(e),
                })
        else:
            if mode == "command":
                try:
                    from src.control.dictation_controller import DictationController
                    DictationController().dictate(result.text)
                    await _send(websocket, {
                        "type": "command_result",
                        "matched": "dictation",
                        "executed": True,
                        "action": f"Typed: {result.text}",
                    })
                    command_matched = "dictation"
                    command_executed = True
                except Exception:
                    await _send(websocket, {
                        "type": "command_result",
                        "matched": None,
                        "executed": False,
                        "action": "Command not recognized",
                    })

    therapy_pipeline = app.state.therapy_pipeline
    if therapy_pipeline and mode in ("therapy", "mixed"):
        ref = reference_text or result.text
        feedback = await loop.run_in_executor(
            None, therapy_pipeline.analyze, audio_path, result, ref
        )
        if feedback:
            await _send(websocket, {
                "type": "therapy_feedback",
                "guidance": feedback.get("guidance", []),
                "errors": feedback.get("identified_errors", []),
                "tone_errors": feedback.get("tone_errors", []),
            })
            _persist_phoneme_errors(feedback)

    db = app.state.db_manager
    sid = app.state.session_id
    if db and sid:
        db.save_utterance(
            session_id=sid,
            recognized_text=result.text,
            reference_text=reference_text,
            command_matched=command_matched,
            command_executed=command_executed,
            whisper_language=result.language,
        )


# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------

def _persist_phoneme_errors(feedback: dict) -> None:
    """
    Persist phoneme and tone errors from a therapy feedback dict to the database.
    Called from both the REST transcribe endpoint and the WebSocket audio handler
    to keep the two code paths in sync.
    """
    db = app.state.db_manager
    uid = app.state.user_id
    if not db or not uid:
        return

    for err in feedback.get("identified_errors", []):
        db.upsert_phoneme_error(
            user_id=uid,
            error_type=err.get("type", "substitution"),
            expected=err.get("expected", ""),
            produced=err.get("produced"),
            context_word=err.get("context_word"),
        )

    for terr in feedback.get("tone_errors", []):
        db.upsert_phoneme_error(
            user_id=uid,
            error_type="tone_error",
            expected=str(terr.get("expected_tone", "")),
            produced=str(terr.get("detected_tone", "")),
            context_word=terr.get("character"),
        )


async def _send(websocket: WebSocket, data: dict):
    try:
        await websocket.send_json(data)
    except Exception as e:
        logger.warning(f"Failed to send WS message: {e}")
