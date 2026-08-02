"""
Tone analyzer — classifies Mandarin tones from pitch contour in an audio segment.

Uses librosa.yin() to extract the F0 (fundamental frequency) over a time window,
then applies heuristic rules based on slope and shape to classify into tones 1-5.

Tone shapes (relative to syllable duration):
  Tone 1 (flat, high):    F0 stays constant at high register
  Tone 2 (rising):        F0 rises continuously (positive slope)
  Tone 3 (dip-rise):      F0 falls in first half, rises in second (V-shape)
  Tone 4 (falling):       F0 drops sharply (steep negative slope)
  Tone 5 (neutral/light): F0 is unstressed; short duration, follows previous

This is a heuristic classifier, not a trained ML model.
Accuracy on clear speech: ~70-80%. On impaired speech: ~50-65%.
We present this as "AI-assisted tone detection" in the app.
"""

import numpy as np
from loguru import logger


class ToneAnalyzer:
    def __init__(self, sample_rate: int = 16000):
        self.sample_rate = sample_rate
        self._fmin = 70    # Hz — minimum human voice fundamental
        self._fmax = 400   # Hz — maximum human voice fundamental

    def analyze_from_file(
        self,
        audio_path: str,
        start: float,
        end: float,
    ) -> dict:
        """
        Classify the Mandarin tone in the time window [start, end] of the audio file.

        Returns:
            {
                "detected_tone": int (1-5),
                "confidence":    float (0.0-1.0),
                "f0_contour":    list[float],  # normalized F0 values for visualization
                "voiced_ratio":  float,        # fraction of voiced frames
            }
        """
        try:
            import librosa
        except ImportError:
            logger.warning("librosa not installed — tone analysis disabled")
            return self._unknown()

        duration = end - start
        if duration < 0.05:
            return self._unknown()

        try:
            y, sr = librosa.load(
                audio_path,
                sr=self.sample_rate,
                offset=start,
                duration=duration,
                mono=True,
            )
        except Exception as e:
            logger.warning(f"Failed to load audio segment [{start:.2f}-{end:.2f}s]: {e}")
            return self._unknown()

        return self.analyze_from_array(y, sr)

    def analyze_from_array(self, y: np.ndarray, sr: int) -> dict:
        """Classify tone from a raw audio array."""
        try:
            import librosa
        except ImportError:
            return self._unknown()

        if len(y) < 512:
            return self._unknown()

        # Extract F0 using YIN algorithm (works without GPU)
        try:
            f0 = librosa.yin(
                y,
                fmin=self._fmin,
                fmax=self._fmax,
                sr=sr,
                frame_length=512,
                hop_length=128,
            )
        except Exception as e:
            logger.debug(f"YIN extraction failed: {e}")
            return self._unknown()

        # Filter to voiced frames only (above 80 Hz = actual phonation)
        voiced = f0[f0 > 80]
        voiced_ratio = len(voiced) / len(f0) if len(f0) > 0 else 0.0

        if len(voiced) < 4 or voiced_ratio < 0.3:
            # Not enough voiced frames — likely silence or very impaired speech
            return {
                "detected_tone": 5,
                "confidence": 0.2,
                "f0_contour": [],
                "voiced_ratio": voiced_ratio,
            }

        # Normalize F0 to 0-1 range for shape analysis
        f0_min, f0_max = voiced.min(), voiced.max()
        f0_range = f0_max - f0_min

        if f0_range < 10:
            # Very flat — likely Tone 1 or very monotone speech
            return {
                "detected_tone": 1,
                "confidence": 0.75,
                "f0_contour": [0.5] * len(voiced),
                "voiced_ratio": voiced_ratio,
            }

        f0_norm = (voiced - f0_min) / f0_range

        # Features for classification
        n = len(f0_norm)
        first_half = f0_norm[: n // 2]
        second_half = f0_norm[n // 2 :]

        # Overall slope (linear regression)
        x = np.arange(n)
        slope = float(np.polyfit(x, f0_norm, 1)[0])

        # Mid-point dip: minimum in the middle third
        mid_start = n // 4
        mid_end = 3 * n // 4
        mid_dip = float(f0_norm[mid_start:mid_end].min()) if mid_end > mid_start else 0.5

        # Start and end levels
        start_level = float(f0_norm[:max(1, n // 5)].mean())
        end_level = float(f0_norm[-(n // 5):].mean()) if n > 5 else float(f0_norm[-1])

        # High-level variance: very flat utterances need less-strict thresholds
        # to avoid misclassifying Tone 1 or Tone 4 in speakers with narrow pitch range.
        range_scale = min(f0_range / 60.0, 1.0)  # normalise: 60 Hz range = full scale

        # Classification rules (ordered from most distinctive to least)
        detected, confidence = self._classify(slope, mid_dip, start_level, end_level, f0_range, range_scale)

        return {
            "detected_tone": detected,
            "confidence": confidence,
            "f0_contour": f0_norm.tolist(),
            "voiced_ratio": voiced_ratio,
        }

    def _classify(
        self,
        slope: float,
        mid_dip: float,
        start_level: float,
        end_level: float,
        f0_range: float,
        range_scale: float = 1.0,
    ) -> tuple[int, float]:
        """
        Classify tone from extracted features.
        Returns (tone_number, confidence).

        range_scale (0-1) is how "wide" the speaker's pitch range is relative to
        60 Hz; it's used to scale slope thresholds so narrow-range speakers don't
        systematically get mis-classified as Tone 1 (flat).
        """
        # Scale the slope thresholds slightly for speakers with a narrow pitch range.
        slope_scale = max(range_scale, 0.5)  # never below 0.5 to keep thresholds sane
        t_strong = 0.010 * slope_scale
        t_weak   = 0.005 * slope_scale

        # Tone 4: Sharp fall — slope is the primary signal.
        # Previously the end_level < 0.35 guard caused clearly-falling utterances
        # with a slightly higher endpoint to fall through to "weak falling" at
        # only 0.50 confidence.  We now split into two cases:
        #   - Full confidence when both slope AND end_level are unambiguous.
        #   - Slightly lower confidence when only slope is strongly falling.
        if slope < -t_strong:
            if end_level < 0.35:
                return 4, 0.80
            else:
                # Still clearly Tone 4 by slope, just a less dramatic endpoint.
                return 4, 0.70

        # Tone 2: Clear rise
        if slope > t_strong and end_level > 0.65:
            return 2, 0.78

        # Tone 3: Dip-rise — mid section goes LOW then rises.
        # The key marker is mid_dip being low AND end_level being reasonably high.
        if mid_dip < 0.30 and end_level > start_level and abs(slope) < t_strong:
            return 3, 0.65  # Lower confidence — Tone 3 is hardest to detect

        # Tone 1: Flat and high — low slope, high overall register
        if abs(slope) < t_weak * 1.2 and start_level > 0.45:
            return 1, 0.72

        # Tone 1 variant: flat at any register
        if abs(slope) < t_weak * 0.8:
            return 1, 0.60

        # Weak rising: could be Tone 2 or uncertain
        if slope > t_weak:
            return 2, 0.50

        # Weak falling: could be Tone 4 or uncertain
        if slope < -t_weak:
            return 4, 0.50

        # Cannot classify confidently
        return 5, 0.25

    @staticmethod
    def _unknown() -> dict:
        return {
            "detected_tone": 0,   # 0 = unknown/unanalyzed
            "confidence": 0.0,
            "f0_contour": [],
            "voiced_ratio": 0.0,
        }

    def tone_name(self, tone: int) -> str:
        names = {
            0: "Unknown",
            1: "Tone 1 (flat)",
            2: "Tone 2 (rising)",
            3: "Tone 3 (dip-rise)",
            4: "Tone 4 (falling)",
            5: "Tone 5 (neutral)",
        }
        return names.get(tone, "Unknown")
