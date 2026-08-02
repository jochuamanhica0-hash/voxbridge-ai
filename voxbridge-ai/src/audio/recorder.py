"""
Audio recorder — captures microphone input at 16kHz mono.
Used for push-to-talk: call start_recording(), then stop_recording() to get the WAV path.
"""

import os
import time
import tempfile
import threading
import numpy as np
import sounddevice as sd
import soundfile as sf
from loguru import logger


SAMPLE_RATE = 16000
CHANNELS = 1
DTYPE = "float32"


class AudioRecorder:
    def __init__(self, sample_rate: int = SAMPLE_RATE, temp_dir: str = "temp"):
        self.sample_rate = sample_rate
        self.temp_dir = temp_dir
        self._recording = False
        self._frames: list[np.ndarray] = []
        self._stream = None
        os.makedirs(temp_dir, exist_ok=True)

    def _callback(self, indata: np.ndarray, frames: int, time_info, status):
        if status:
            logger.warning(f"Audio callback status: {status}")
        if self._recording:
            self._frames.append(indata.copy())

    def start_recording(self):
        """Begin capturing audio from the default microphone."""
        self._frames = []
        self._recording = True
        self._stream = sd.InputStream(
            samplerate=self.sample_rate,
            channels=CHANNELS,
            dtype=DTYPE,
            callback=self._callback,
            blocksize=1024,
        )
        self._stream.start()
        logger.debug("Recording started")

    def stop_recording(self) -> str | None:
        """
        Stop capturing and save audio to a temp WAV file.
        Returns the file path, or None if no audio was captured.
        """
        self._recording = False
        if self._stream:
            self._stream.stop()
            self._stream.close()
            self._stream = None

        if not self._frames:
            logger.warning("No audio frames captured")
            return None

        audio = np.concatenate(self._frames, axis=0).flatten()

        # Filter out near-silent recordings (less than 0.3 seconds of real audio)
        duration = len(audio) / self.sample_rate
        if duration < 0.3:
            logger.warning(f"Recording too short ({duration:.2f}s), discarding")
            return None

        path = os.path.join(self.temp_dir, f"audio_{int(time.time() * 1000)}.wav")
        sf.write(path, audio, self.sample_rate, subtype="PCM_16")
        logger.debug(f"Audio saved: {path} ({duration:.2f}s)")
        return path

    def record_blocking(self, duration_seconds: float) -> str | None:
        """
        Record for a fixed duration (blocking). Useful for scripts and tests.
        """
        self.start_recording()
        time.sleep(duration_seconds)
        return self.stop_recording()

    @staticmethod
    def list_devices():
        """Print available audio input devices."""
        print(sd.query_devices())
