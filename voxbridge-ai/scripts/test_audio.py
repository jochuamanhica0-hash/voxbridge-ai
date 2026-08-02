"""
Week 1 test script -- validates the full audio pipeline:
  Microphone -> WAV file -> Whisper -> timestamped words printed to terminal

Usage:
    python scripts/test_audio.py                    # 4-second recording in Mandarin
    python scripts/test_audio.py --lang en          # English
    python scripts/test_audio.py --duration 6       # 6-second recording
    python scripts/test_audio.py --file myfile.wav  # Skip recording, transcribe existing file
"""

import sys
import os
import argparse
import time

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.audio.recorder import AudioRecorder
from src.stt.transcriber import Transcriber


def main():
    parser = argparse.ArgumentParser(description="VoxBridge audio pipeline test")
    parser.add_argument("--lang", default="zh", help="Language code (zh, en, null=auto)")
    parser.add_argument("--duration", type=float, default=4.0, help="Recording duration in seconds")
    parser.add_argument("--file", default=None, help="Path to existing WAV file to transcribe")
    parser.add_argument("--model", default="base", help="Whisper model size (tiny, base, small)")
    args = parser.parse_args()

    language = None if args.lang == "null" else args.lang

    print("\n" + "=" * 60)
    print("  VoxBridge AI - Audio Pipeline Test")
    print(f"  Model: whisper-{args.model} | Language: {language or 'auto'}")
    print(f"{'='*60}\n")

    # ── Step 1: Get audio ──────────────────────────────────────────────────────
    if args.file:
        audio_path = args.file
        print(f"Using existing file: {audio_path}\n")
    else:
        recorder = AudioRecorder(temp_dir="temp")

        print(f"Recording for {args.duration} seconds...")
        print(">>> SPEAK NOW <<<\n")

        recorder.start_recording()
        time.sleep(args.duration)
        audio_path = recorder.stop_recording()

        if not audio_path:
            print("ERROR: No audio captured. Check your microphone.")
            print("Available devices:")
            AudioRecorder.list_devices()
            sys.exit(1)

        print(f"Audio saved: {audio_path}\n")

    # ── Step 2: Transcribe ─────────────────────────────────────────────────────
    print("Transcribing with Whisper (first run downloads ~75MB model)...\n")

    start = time.time()
    transcriber = Transcriber(model_size=args.model, language=language)
    result = transcriber.transcribe(audio_path)
    elapsed = time.time() - start

    if result is None:
        print("ERROR: Transcription failed. Check logs for details.")
        sys.exit(1)

    # ── Step 3: Display results ────────────────────────────────────────────────
    print("-" * 60)
    print(f"  Detected language : {result.language}")
    print(f"  Full text         : {result.text}")
    print(f"  Transcription time: {elapsed:.2f}s")
    print(f"  Word count        : {len(result.words)}")
    print(f"{'─'*60}\n")

    if result.words:
        print("  Per-word breakdown:")
        print(f"  {'Word':<15} {'Start':>6} {'End':>6} {'Confidence':>12}")
        print(f"  {'-'*15} {'-'*6} {'-'*6} {'-'*12}")
        for w in result.words:
            filled = int(w.probability * 10)
            bar = "#" * filled + "." * (10 - filled)
            print(f"  {w.word:<15} {w.start:>5.2f}s {w.end:>5.2f}s  {bar} {w.probability:.2f}")
    else:
        print("  No words detected (silence or very short audio)")

    print("\n" + "=" * 60)
    print("  Test PASSED - audio pipeline is working correctly.")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()
