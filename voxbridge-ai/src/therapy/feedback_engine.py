"""
Feedback engine — maps phoneme/tone errors to SLP-style corrective guidance.

Input:  structured errors from PhonemeAnalyzer
Output: plain-language corrective text, targeted exercises, identified pattern keys

The feedback is clinical and specific, NOT gamified (no scores, stars, or streaks).
Language mirrors what a speech-language pathologist would say to a patient.
"""

import json
import os
from loguru import logger


# Load phoneme guides at module level
_GUIDES_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "data", "phoneme_guides")


def _load_guides() -> dict:
    guides = {}
    for fname in ("mandarin_errors.json", "english_errors.json"):
        path = os.path.join(_GUIDES_DIR, fname)
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    # Merge sub-dicts by section
                    for section, entries in data.items():
                        if section.startswith("_"):
                            continue
                        guides.setdefault(section, {}).update(entries)
            except Exception as e:
                logger.warning(f"Failed to load {fname}: {e}")
    return guides


_GUIDES: dict = _load_guides()


class FeedbackEngine:

    def generate(
        self,
        character_errors: list[dict],
        tone_errors: list[dict],
        low_clarity: list[dict],
        language: str = "zh",
    ) -> dict:
        """
        Convert raw error lists into SLP-style feedback.

        Returns:
            {
                "guidance":            list[str],  # SLP corrective text (ordered by priority)
                "exercises":           list[dict], # suggested practice items
                "identified_patterns": list[str],  # error pattern keys for DB tracking
            }
        """
        guidance: list[str] = []
        exercises: list[dict] = []
        patterns: list[str] = []

        # ── Tone errors (highest priority for Mandarin) ───────────────────────
        if language == "zh" and tone_errors:
            for err in tone_errors[:3]:  # Max 3 tone error notes per utterance
                key = f"tone{err['expected_tone']}_as_tone{err['detected_tone']}"
                guide = _GUIDES.get("tone_errors", {}).get(key)
                if guide:
                    char = err.get("character", "")
                    pinyin = err.get("expected_pinyin", "")
                    guidance.append(
                        f"On '{char}' ({pinyin}): {guide['guidance']}"
                    )
                    patterns.append(f"tone:{key}")
                    if guide.get("minimal_pairs"):
                        exercises.append({
                            "type": guide.get("exercise_type", "tone_contour_practice"),
                            "target_pairs": guide["minimal_pairs"],
                            "focus": f"Tone {err['expected_tone']} vs Tone {err['detected_tone']}",
                            "character": char,
                        })

        # ── Character substitution errors ──────────────────────────────────────
        for err in character_errors[:2]:  # Max 2 character error notes
            if err["type"] == "substitution":
                exp = err.get("expected", "")
                prod = err.get("produced", "")
                exp_py = err.get("expected_pinyin", "")
                prod_py = err.get("produced_pinyin", "")

                if language == "zh" and exp and prod:
                    # Look for a consonant-level guide
                    # Extract initial consonant from pinyin for guide lookup
                    initial_key = self._get_consonant_key(exp_py, prod_py)
                    guide = _GUIDES.get("consonant_errors", {}).get(initial_key)
                    if guide:
                        guidance.append(
                            f"'{exp}' ({exp_py}) was heard as '{prod}' ({prod_py}): {guide['guidance']}"
                        )
                        patterns.append(f"consonant:{initial_key}")
                        if guide.get("minimal_pairs"):
                            exercises.append({
                                "type": guide.get("exercise_type", "minimal_pair_consonant"),
                                "target_pairs": guide["minimal_pairs"],
                                "focus": f"{exp_py} vs {prod_py}",
                            })
                    else:
                        guidance.append(
                            f"'{exp}' ({exp_py}) was heard as '{prod}' ({prod_py}). "
                            f"Practice saying '{exp}' slowly and clearly."
                        )
                        patterns.append(f"char_sub:{exp}>{prod}")

                elif language == "en" and exp and prod:
                    key = f"{prod}_as_{exp}"
                    guide = _GUIDES.get("english_errors", {}).get(key)
                    if guide:
                        guidance.append(f"'{exp}' was heard as '{prod}': {guide['guidance']}")
                        patterns.append(f"en_consonant:{key}")
                    else:
                        guidance.append(
                            f"'{exp}' was heard as '{prod}'. "
                            f"Focus on the sound at the beginning of '{exp}'."
                        )

            elif err["type"] == "omission":
                exp = err.get("expected", "")
                exp_py = err.get("expected_pinyin", "")
                if exp:
                    guidance.append(
                        f"'{exp}' ({exp_py}) was not heard. "
                        f"Make sure to pronounce every syllable clearly."
                    )
                    patterns.append(f"omission:{exp}")

        # ── Low-clarity words (English) ───────────────────────────────────────
        if low_clarity:
            words = [item["word"] for item in low_clarity[:3]]
            guidance.append(
                f"These words were unclear: {', '.join(words)}. "
                f"Try speaking more slowly and opening your mouth wider."
            )
            patterns.append("clarity:low_confidence")

        # ── No errors found ───────────────────────────────────────────────────
        if not guidance:
            if language == "zh":
                guidance.append(
                    "Pronunciation clear on this attempt. "
                    "Try a longer phrase to surface specific patterns."
                )
            else:
                guidance.append(
                    "Speech was clear. Try a more complex sentence to identify specific areas to work on."
                )

        return {
            "guidance": guidance,
            "exercises": exercises,
            "identified_patterns": patterns,
        }

    def _get_consonant_key(self, ref_pinyin: str, rec_pinyin: str) -> str:
        """
        Attempt to build a consonant error key from two pinyin strings.
        e.g. "shi4" vs "si4" -> "sh_as_s"
        """
        def get_initial(py: str) -> str:
            initials = ["zh", "ch", "sh", "ng", "b", "p", "m", "f",
                        "d", "t", "n", "l", "g", "k", "h", "j", "q",
                        "x", "r", "z", "c", "s", "y", "w"]
            py = py.rstrip("1234567890").lower()
            for init in initials:
                if py.startswith(init):
                    return init
            return py[:1] if py else ""

        ref_init = get_initial(ref_pinyin)
        rec_init = get_initial(rec_pinyin)

        if ref_init and rec_init and ref_init != rec_init:
            # Convention matches JSON keys: "sh_as_s" = expected sh, produced s
            return f"{ref_init}_as_{rec_init}"
        return ""
