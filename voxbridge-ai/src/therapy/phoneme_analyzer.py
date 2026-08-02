"""
Phoneme analyzer — extracts pronunciation errors by comparing what the user said
against what they were supposed to say.

For Mandarin: uses character-level alignment (difflib) + tone analysis (librosa).
For English: uses word-level alignment + Whisper confidence as a clarity proxy.

The output is a list of structured error objects, NOT scores.
These errors are passed to feedback_engine.py which converts them to SLP-style guidance.
"""

import difflib
from loguru import logger

from src.therapy.lexicon import text_to_pinyin, is_mandarin_text, align_pinyin, is_mandarin_char
from src.therapy.tone_analyzer import ToneAnalyzer


class PhonemeAnalyzer:
    def __init__(self):
        self._tone_analyzer = ToneAnalyzer()

    def analyze(
        self,
        audio_path: str,
        recognized_text: str,
        reference_text: str,
        word_timestamps: list,  # list of WordResult from Transcriber
    ) -> dict:
        """
        Compare recognized_text against reference_text and return structured errors.

        Returns:
            {
                "character_errors": list[dict],  # substitutions, omissions
                "tone_errors":      list[dict],  # wrong tones
                "low_clarity":      list[dict],  # words Whisper was uncertain about
                "language":         str,         # "zh" or "en"
            }
        """
        is_zh = is_mandarin_text(reference_text)

        if is_zh:
            return self._analyze_mandarin(audio_path, recognized_text, reference_text, word_timestamps)
        else:
            return self._analyze_english(recognized_text, reference_text, word_timestamps)

    # ── Mandarin Analysis ─────────────────────────────────────────────────────

    def _analyze_mandarin(
        self,
        audio_path: str,
        recognized: str,
        reference: str,
        word_timestamps: list,
    ) -> dict:
        character_errors = []
        tone_errors = []

        # Step 1: Character-level alignment
        alignments = align_pinyin(reference, recognized)

        for alignment in alignments:
            if alignment["type"] == "substitution":
                character_errors.append({
                    "type": "substitution",
                    "expected": alignment["char_ref"],
                    "produced": alignment["char_rec"],
                    "expected_pinyin": alignment["pinyin_ref"],
                    "produced_pinyin": alignment["pinyin_rec"],
                    "context_word": alignment["char_ref"],
                })
            elif alignment["type"] == "omission":
                character_errors.append({
                    "type": "omission",
                    "expected": alignment["char_ref"],
                    "produced": None,
                    "expected_pinyin": alignment["pinyin_ref"],
                    "produced_pinyin": None,
                    "context_word": alignment["char_ref"],
                })

        # Step 2: Tone analysis for each word segment
        tone_errors = self._analyze_tones(audio_path, reference, word_timestamps)

        return {
            "character_errors": character_errors,
            "tone_errors": tone_errors,
            "low_clarity": [],
            "language": "zh",
        }

    def _analyze_tones(
        self,
        audio_path: str,
        reference_text: str,
        word_timestamps: list,
    ) -> list[dict]:
        """
        For each word in the timestamp list, analyze its tone and compare
        against the expected tone from the reference text.
        """
        if not audio_path or not word_timestamps:
            return []

        ref_chars = [c for c in reference_text if is_mandarin_char(c)]
        if not ref_chars:
            return []

        ref_pinyin = text_to_pinyin("".join(ref_chars))
        tone_errors = []

        # Map word timestamps to reference characters
        # (words from Whisper may contain multiple characters)
        char_idx = 0
        for word_data in word_timestamps:
            word = word_data.word if hasattr(word_data, "word") else word_data.get("word", "")
            start = word_data.start if hasattr(word_data, "start") else word_data.get("start", 0)
            end = word_data.end if hasattr(word_data, "end") else word_data.get("end", 0)

            word_chars = [c for c in word if is_mandarin_char(c)]
            if not word_chars:
                continue

            # Analyze the tone for this word's audio segment
            tone_result = self._tone_analyzer.analyze_from_file(audio_path, start, end)
            detected_tone = tone_result["detected_tone"]
            confidence = tone_result["confidence"]

            # Compare against expected tone for each character in this word
            for char in word_chars:
                if char_idx < len(ref_pinyin):
                    expected_tone = ref_pinyin[char_idx]["tone"]
                    expected_char = ref_pinyin[char_idx]["char"]
                    expected_tp = ref_pinyin[char_idx]["tone_pinyin"]

                    # Only report confident mismatches (avoid noisy false positives)
                    if (
                        detected_tone not in (0, 5)      # has a classifiable result
                        and expected_tone not in (0, 5)  # reference has a known tone
                        and detected_tone != expected_tone
                        and confidence >= 0.45           # reasonably confident
                    ):
                        tone_errors.append({
                            "character": expected_char,
                            "expected_tone": expected_tone,
                            "detected_tone": detected_tone,
                            "expected_pinyin": expected_tp,
                            "confidence": confidence,
                            "f0_contour": tone_result["f0_contour"][:20],  # first 20 points
                        })

                    char_idx += 1

        return tone_errors

    # ── English Analysis ──────────────────────────────────────────────────────

    def _analyze_english(
        self,
        recognized: str,
        reference: str,
        word_timestamps: list,
    ) -> dict:
        """
        For English, use word-level edit distance + Whisper confidence.
        Low-confidence words (< 0.65) are flagged as needing attention.
        """
        ref_words = reference.lower().split()
        rec_words = recognized.lower().split()

        character_errors = []

        # Word-level diff
        matcher = difflib.SequenceMatcher(None, ref_words, rec_words)
        for tag, i1, i2, j1, j2 in matcher.get_opcodes():
            if tag == "replace":
                for k in range(max(i2 - i1, j2 - j1)):
                    ref_w = ref_words[i1 + k] if (i1 + k) < len(ref_words) else ""
                    rec_w = rec_words[j1 + k] if (j1 + k) < len(rec_words) else ""
                    if ref_w or rec_w:
                        character_errors.append({
                            "type": "substitution",
                            "expected": ref_w,
                            "produced": rec_w,
                            "context_word": ref_w,
                        })
            elif tag == "delete":
                for k in range(i1, i2):
                    character_errors.append({
                        "type": "omission",
                        "expected": ref_words[k],
                        "produced": None,
                        "context_word": ref_words[k],
                    })

        # Low-confidence words from Whisper
        low_clarity = []
        for word_data in word_timestamps:
            prob = word_data.probability if hasattr(word_data, "probability") else word_data.get("probability", 1.0)
            word = word_data.word if hasattr(word_data, "word") else word_data.get("word", "")
            if prob < 0.65:
                low_clarity.append({
                    "word": word.strip(),
                    "whisper_confidence": round(prob, 3),
                })

        return {
            "character_errors": character_errors,
            "tone_errors": [],
            "low_clarity": low_clarity,
            "language": "en",
        }
