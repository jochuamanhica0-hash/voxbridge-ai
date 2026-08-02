"""
Downloads the required models for VoxBridge AI.
Run this once before starting the application for the first time.

Usage: python scripts/download_models.py
"""

import sys
import os

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


def download_whisper():
    print("\n[1/2] Downloading Whisper base model (~75MB)...")
    print("      This will be cached in the models/ directory.\n")
    try:
        from faster_whisper import WhisperModel
        model = WhisperModel("base", device="cpu", compute_type="int8", download_root="models")
        # Run a quick warm-up
        import tempfile, soundfile as sf, numpy as np
        tmp = tempfile.mktemp(suffix=".wav")
        sf.write(tmp, np.zeros(16000, dtype=np.float32), 16000)
        list(model.transcribe(tmp, language="zh")[0])
        os.remove(tmp)
        print("  ✓ Whisper base model ready\n")
    except Exception as e:
        print(f"  ✗ Failed to download Whisper: {e}")
        print("    Install dependencies first: pip install -r requirements.txt\n")


def check_piper():
    print("[2/2] Checking Piper TTS setup...")
    piper_exe = os.path.join("models", "piper", "piper.exe")
    piper_model = os.path.join("models", "piper", "zh_TW-default.onnx")

    if os.path.exists(piper_exe) and os.path.exists(piper_model):
        print("  ✓ Piper TTS already installed\n")
    else:
        print("  ⚠  Piper TTS not found at models/piper/")
        print("     Download manually from: https://github.com/rhasspy/piper/releases")
        print("     Place piper.exe and a zh_TW voice .onnx file in models/piper/")
        print("     TTS feedback will be disabled until Piper is installed.\n")


def main():
    print("=" * 55)
    print("  VoxBridge AI — Model Downloader")
    print("=" * 55)

    os.makedirs("models", exist_ok=True)
    os.makedirs(os.path.join("models", "piper"), exist_ok=True)

    download_whisper()
    check_piper()

    print("=" * 55)
    print("  Done. Run `python main.py` to start the backend.")
    print("=" * 55)


if __name__ == "__main__":
    main()
