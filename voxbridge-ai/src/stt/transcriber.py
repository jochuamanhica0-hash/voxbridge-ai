"""
Speech-to-Text using faster-whisper.
Returns full transcription plus per-word timestamps and confidence scores.
word_timestamps=True is critical -- it powers both command matching and therapy analysis.
"""

import os
import threading
from dataclasses import dataclass
from loguru import logger
from faster_whisper import WhisperModel


@dataclass
class WordResult:
    word: str
    start: float       # seconds from audio start
    end: float         # seconds from audio start
    probability: float # Whisper's confidence (0.0-1.0)


@dataclass
class TranscriptionResult:
    text: str                  # Full recognized text (stripped)
    words: list[WordResult]    # Per-word details
    language: str              # Detected/forced language code
    duration: float            # Audio duration in seconds
    avg_log_prob: float = 0.0  # Whisper average log-probability (quality proxy; closer to 0 = better)


class Transcriber:
    def __init__(
        self,
        model_size: str = "base",
        language: str | None = "zh",
        device: str = "cpu",
        compute_type: str = "int8",
        models_dir: str = "models",
    ):
        self.language = language
        self._model: WhisperModel | None = None
        self._model_size = model_size
        self._device = device
        self._compute_type = compute_type
        self._models_dir = models_dir
        # Prevents two threads from loading the model simultaneously at startup
        self._load_lock = threading.Lock()

    def _load(self):
        # Fast path: no lock needed once already loaded
        if self._model is not None:
            return
        with self._load_lock:
            # Double-check after acquiring the lock; only the first thread loads
            if self._model is not None:
                return
            logger.info(f"Loading Whisper model '{self._model_size}' on {self._device}...")
            self._model = WhisperModel(
                self._model_size,
                device=self._device,
                compute_type=self._compute_type,
                download_root=self._models_dir,
                num_workers=2,
            )
            logger.info("Whisper model loaded")

    def transcribe(self, audio_path: str) -> TranscriptionResult | None:
        """
        Transcribe an audio file. Returns a TranscriptionResult with per-word data.
        Returns None if the file does not exist or transcription fails.
        """
        if not os.path.exists(audio_path):
            logger.error(f"Audio file not found: {audio_path}")
            return None

        self._load()

        try:
            segments, info = self._model.transcribe(
                audio_path,
                language=self.language,
                word_timestamps=True,
                beam_size=5,
                vad_filter=True,          # Built-in VAD to skip silence
                vad_parameters=dict(min_silence_duration_ms=500),
            )

            words: list[WordResult] = []
            full_text_parts: list[str] = []
            log_probs: list[float] = []

            # faster-whisper returns a lazy generator -- consume it exactly once.
            for segment in segments:
                if hasattr(segment, "avg_log_prob") and segment.avg_log_prob is not None:
                    log_probs.append(segment.avg_log_prob)
                if segment.words:
                    for w in segment.words:
                        word = w.word.strip()
                        if word:
                            words.append(WordResult(
                                word=word,
                                start=w.start,
                                end=w.end,
                                probability=w.probability,
                            ))
                            full_text_parts.append(word)

            full_text = " ".join(full_text_parts).strip()

            # For Chinese, remove spaces between characters -- but only if the
            # text actually contains CJK characters (skip English commands).
            if info.language in ("zh", "yue"):
                has_cjk = any('\u4e00' <= c <= '\u9fff' for c in full_text)
                if has_cjk:
                    full_text = full_text.replace(" ", "")

            duration = info.duration if hasattr(info, "duration") else 0.0

            # avg_log_prob: segment-level quality proxy.
            # Typical good speech: > -0.5. Values below -1.0 may indicate hallucination.
            avg_log_prob = sum(log_probs) / len(log_probs) if log_probs else 0.0

            logger.debug(
                f"Transcribed ({info.language}): '{full_text}' "
                f"[{len(words)} words, {duration:.1f}s, avg_log_prob={avg_log_prob:.3f}]"
            )

            return TranscriptionResult(
                text=full_text,
                words=words,
                language=info.language,
                duration=duration,
                avg_log_prob=avg_log_prob,
            )

        except Exception as e:
            logger.error(f"Transcription failed: {e}")
            return None

    def set_language(self, language: str | None):
        """Switch language without reloading the model.

        Thread-safe: updating a simple attribute is atomic in CPython.
        The change takes effect on the next call to transcribe().
        """
        self.language = language
        logger.info(f"Transcriber language set to: {language or 'auto-detect'}")

    @property
    def is_loaded(self) -> bool:
        """True if the Whisper model has been loaded into memory."""
        return self._model is not None
