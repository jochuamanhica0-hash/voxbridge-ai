"""
Voice Activity Detection using Silero VAD.
Used to detect when speech starts and stops automatically.
This is optional -- push-to-talk works without it.
"""

import numpy as np
from loguru import logger


def _try_import_torch():
    """Lazily import torch so that VAD remains optional when torch is not installed."""
    try:
        import torch  # noqa: F401
        return torch
    except ImportError:
        return None


class SileroVAD:
    def __init__(self, threshold: float = 0.5, sample_rate: int = 16000):
        self.threshold = threshold
        self.sample_rate = sample_rate
        self._model = None
        self._loaded = False

    def _load(self):
        if self._loaded:
            return
        torch = _try_import_torch()
        if torch is None:
            logger.warning("torch not installed -- Silero VAD disabled.")
            return
        try:
            model, utils = torch.hub.load(
                repo_or_dir="snakers4/silero-vad",
                model="silero_vad",
                force_reload=False,
                trust_repo=True,
            )
            self._model = model
            (
                self._get_speech_timestamps,
                _,
                self._read_audio,
                _,
                _,
            ) = utils
            self._loaded = True
            logger.info("Silero VAD loaded")
        except Exception as e:
            logger.warning(f"Silero VAD failed to load: {e}. VAD disabled.")

    def contains_speech(self, audio_path: str) -> bool:
        """Return True if the audio file contains detectable speech."""
        self._load()
        if not self._loaded:
            return True  # Assume speech if VAD is unavailable

        try:
            wav = self._read_audio(audio_path, sampling_rate=self.sample_rate)
            timestamps = self._get_speech_timestamps(
                wav, self._model, threshold=self.threshold, sampling_rate=self.sample_rate
            )
            return len(timestamps) > 0
        except Exception as e:
            logger.warning(f"VAD check failed: {e}")
            return True

    def get_speech_duration(self, audio_path: str) -> float:
        """Return total duration of speech segments in seconds."""
        self._load()
        if not self._loaded:
            return 0.0

        try:
            wav = self._read_audio(audio_path, sampling_rate=self.sample_rate)
            timestamps = self._get_speech_timestamps(
                wav, self._model, threshold=self.threshold, sampling_rate=self.sample_rate
            )
            total = sum(t["end"] - t["start"] for t in timestamps)
            return total / self.sample_rate
        except Exception as e:
            logger.warning(f"VAD duration check failed: {e}")
            return 0.0
