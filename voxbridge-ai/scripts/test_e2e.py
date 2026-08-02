"""
End-to-end integration test.
Starts the full backend (main.py init path), sends a WAV file to /api/transcribe,
verifies transcription + command routing works.

Usage:
    python scripts/test_e2e.py
"""
import sys
import os
import wave
import math
import struct
import time
import json
import threading

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


def make_silence_wav(path: str, duration: float = 1.5, samplerate: int = 16000):
    """Create a silent WAV file."""
    n = int(samplerate * duration)
    with wave.open(path, "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(samplerate)
        wf.writeframes(b"\x00\x00" * n)


def make_tone_wav(path: str, freq: float = 440, duration: float = 1.0, samplerate: int = 16000):
    """Create a simple tone WAV."""
    samples = [
        int(32767 * math.sin(2 * math.pi * freq * t / samplerate))
        for t in range(int(samplerate * duration))
    ]
    with wave.open(path, "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(samplerate)
        wf.writeframes(struct.pack("<" + "h" * len(samples), *samples))


def test_backend_components():
    import yaml
    with open("config.yaml", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)

    print("=== Component Tests ===")

    # 1. Transcriber
    from src.stt.transcriber import Transcriber
    t = Transcriber(
        model_size=cfg["stt"]["model"],
        language=cfg["stt"].get("language"),
        device=cfg["stt"]["device"],
        compute_type=cfg["stt"]["compute_type"],
        models_dir="models",
    )
    os.makedirs("temp", exist_ok=True)
    wav_path = "temp/e2e_test.wav"
    make_silence_wav(wav_path)
    result = t.transcribe(wav_path)
    if result is not None:
        print(f"[OK] Transcriber: text='{result.text}' lang={result.language}")
    else:
        print("[FAIL] Transcriber returned None")
        return False

    # 2. IntentParser
    from src.control.intent_parser import IntentParser
    ip = IntentParser()
    intent = ip.parse("open browser")
    if intent and intent["action"] == "open_app":
        print(f"[OK] IntentParser: 'open browser' -> {intent['action']}")
    else:
        print(f"[FAIL] IntentParser: got {intent}")
        return False

    intent2 = ip.parse("volume up")
    if intent2 and intent2["action"] == "volume_change":
        print(f"[OK] IntentParser: 'volume up' -> {intent2['action']}")
    else:
        print(f"[FAIL] IntentParser 'volume up': got {intent2}")
        return False

    # 3. TherapyPipeline
    from src.therapy.pipeline import TherapyPipeline
    tp = TherapyPipeline(cfg=cfg)
    feedback = tp.analyze(wav_path, result, "test")
    print(f"[OK] TherapyPipeline: feedback={'present' if feedback else 'None (silence)'}")

    # 4. DBManager
    from src.database.db_manager import DBManager
    db = DBManager(db_path=cfg["database"]["path"])
    user_id = db.get_or_create_default_user(
        name=cfg["user"]["default_name"],
        language=cfg["user"]["language"]
    )
    session_id = db.create_session(user_id, "TEST")
    db.save_utterance(
        session_id=session_id,
        recognized_text="test utterance",
        reference_text=None,
        command_matched="open_app",
        command_executed=True,
        whisper_language="zh",
    )
    summary = db.get_progress_summary(user_id)
    print(f"[OK] DBManager: {summary['total_utterances']} utterances on record")

    # 5. ExerciseLoader
    from src.training.exercise_loader import ExerciseLoader
    el = ExerciseLoader()
    exs = el.get_exercises(language="zh", level=1, limit=5)
    print(f"[OK] ExerciseLoader: {len(exs)} exercises (zh, level 1)")

    print()
    print("=== All component tests PASSED ===")
    return True


def test_http_api():
    """Test the HTTP /api/transcribe endpoint via a running server."""
    import urllib.request
    import urllib.error
    import subprocess

    print()
    print("=== HTTP API Test ===")

    python_exe = os.path.abspath("venv/Scripts/python.exe")
    proc = subprocess.Popen(
        [python_exe, "main.py"],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
    )

    # Wait for backend to start (watch for "Server running" in output)
    ready = False
    lines = []
    deadline = time.time() + 20
    while time.time() < deadline:
        line = proc.stdout.readline()
        if not line:
            time.sleep(0.2)
            continue
        lines.append(line.strip())
        print(f"  [backend] {line.strip()}")
        if "Server running" in line or "started server" in line.lower():
            ready = True
            break

    if not ready:
        print("[WARN] Server may not have started; trying anyway...")

    time.sleep(1)

    try:
        # Test /health
        with urllib.request.urlopen("http://127.0.0.1:8765/health", timeout=5) as r:
            h = json.loads(r.read())
            print(f"[OK] GET /health: {h}")

        # Test /api/exercises
        with urllib.request.urlopen("http://127.0.0.1:8765/api/exercises?language=zh&level=1", timeout=5) as r:
            d = json.loads(r.read())
            print(f"[OK] GET /api/exercises: {len(d.get('exercises', []))} exercises")

        # Test /api/transcribe with a WAV file
        import urllib.request
        import io

        wav_path = "temp/e2e_test.wav"
        if not os.path.exists(wav_path):
            make_silence_wav(wav_path)

        with open(wav_path, "rb") as f:
            wav_data = f.read()

        boundary = "----VoxBridgeBoundary"
        body = (
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="audio"; filename="recording.wav"\r\n'
            f"Content-Type: audio/wav\r\n\r\n"
        ).encode() + wav_data + f"\r\n--{boundary}--\r\n".encode()

        req = urllib.request.Request(
            "http://127.0.0.1:8765/api/transcribe",
            data=body,
            headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=30) as r:
            d = json.loads(r.read())
            print(f"[OK] POST /api/transcribe: text='{d.get('text', '')}' cmd={d.get('command_result')}")

        print()
        print("=== HTTP API tests PASSED ===")

    except urllib.error.URLError as e:
        print(f"[FAIL] HTTP error: {e}")
    except Exception as e:
        print(f"[FAIL] {type(e).__name__}: {e}")
    finally:
        proc.terminate()
        proc.wait(timeout=5)


if __name__ == "__main__":
    ok = test_backend_components()
    if ok:
        test_http_api()
