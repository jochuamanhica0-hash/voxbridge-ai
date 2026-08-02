"""
Test script for the therapy module — no microphone needed.
Simulates what happens after Whisper transcription by feeding known
reference/recognized pairs through the phoneme analyzer and feedback engine.

Usage: python scripts/test_therapy.py
"""

import sys
import os

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.therapy.lexicon import text_to_pinyin, is_mandarin_text, align_pinyin
from src.therapy.feedback_engine import FeedbackEngine
from src.therapy.phoneme_analyzer import PhonemeAnalyzer


SEP = "=" * 68


def test_lexicon():
    print(f"\n{SEP}")
    print("  LEXICON TEST — Chinese text to pinyin with tones")
    print(SEP)

    cases = [
        "打开浏览器",
        "你好",
        "妈麻马骂",   # Tones 1 2 3 4 on same vowel
        "谢谢",
    ]

    all_pass = True
    for text in cases:
        result = text_to_pinyin(text)
        print(f"\n  Text: {text}")
        for r in result:
            print(f"    {r['char']} -> {r['tone_pinyin']} (tone {r['tone']})")
        if not result:
            print("  [FAIL] Empty result")
            all_pass = False
        else:
            print("  [PASS]")

    return all_pass


def test_alignment():
    print(f"\n{SEP}")
    print("  ALIGNMENT TEST — Compare reference vs recognized text")
    print(SEP)

    cases = [
        {
            "reference":   "打开浏览器",
            "recognized":  "打开浏器",   # missing 览
            "expect_type": "omission",
        },
        {
            "reference":   "谢谢",
            "recognized":  "些些",       # character substitution
            "expect_type": "substitution",
        },
        {
            "reference":   "你好",
            "recognized":  "你好",       # perfect
            "expect_type": None,
        },
    ]

    all_pass = True
    for case in cases:
        alignments = align_pinyin(case["reference"], case["recognized"])
        errors = [a for a in alignments if a["type"] != "match"]

        ref = case["reference"]
        rec = case["recognized"]
        exp = case["expect_type"]

        print(f"\n  Reference:  {ref}")
        print(f"  Recognized: {rec}")

        if exp is None:
            ok = len(errors) == 0
            print(f"  Errors found: {len(errors)} (expected 0)")
        else:
            ok = any(e["type"] == exp for e in errors)
            print(f"  Errors found: {len(errors)}")
            for e in errors:
                print(f"    - {e['type']}: '{e.get('char_ref','')}' -> '{e.get('char_rec','')}'")

        print(f"  [{'PASS' if ok else 'FAIL'}]")
        if not ok:
            all_pass = False

    return all_pass


def test_feedback_engine():
    print(f"\n{SEP}")
    print("  FEEDBACK ENGINE TEST — SLP-style corrective text")
    print(SEP)

    engine = FeedbackEngine()

    cases = [
        {
            "name": "Tone 2 produced as Tone 1",
            "character_errors": [],
            "tone_errors": [{
                "character": "麻",
                "expected_tone": 2,
                "detected_tone": 1,
                "expected_pinyin": "ma2",
                "confidence": 0.75,
                "f0_contour": [],
            }],
            "low_clarity": [],
            "language": "zh",
        },
        {
            "name": "Tone 3 dip missing (produced as Tone 2)",
            "character_errors": [],
            "tone_errors": [{
                "character": "马",
                "expected_tone": 3,
                "detected_tone": 2,
                "expected_pinyin": "ma3",
                "confidence": 0.65,
                "f0_contour": [],
            }],
            "low_clarity": [],
            "language": "zh",
        },
        {
            "name": "sh/s substitution",
            "character_errors": [{
                "type": "substitution",
                "expected": "是",
                "produced": "思",
                "expected_pinyin": "shi4",
                "produced_pinyin": "si4",
                "context_word": "是",
            }],
            "tone_errors": [],
            "low_clarity": [],
            "language": "zh",
        },
        {
            "name": "English low clarity",
            "character_errors": [],
            "tone_errors": [],
            "low_clarity": [
                {"word": "through", "whisper_confidence": 0.45},
                {"word": "three",   "whisper_confidence": 0.52},
            ],
            "language": "en",
        },
        {
            "name": "No errors (perfect)",
            "character_errors": [],
            "tone_errors": [],
            "low_clarity": [],
            "language": "zh",
        },
    ]

    all_pass = True
    for case in cases:
        print(f"\n  Case: {case['name']}")
        result = engine.generate(
            character_errors=case["character_errors"],
            tone_errors=case["tone_errors"],
            low_clarity=case["low_clarity"],
            language=case["language"],
        )

        guidance = result["guidance"]
        patterns = result["identified_patterns"]
        exercises = result["exercises"]

        ok = len(guidance) > 0
        print(f"  Guidance ({len(guidance)} item{'s' if len(guidance) != 1 else ''}):")
        for g in guidance:
            # Wrap at 60 chars for readability
            words = g.split()
            line, lines = [], []
            for w in words:
                if len(" ".join(line + [w])) > 60:
                    lines.append("    " + " ".join(line))
                    line = [w]
                else:
                    line.append(w)
            if line:
                lines.append("    " + " ".join(line))
            print("\n".join(lines))

        if patterns:
            print(f"  Patterns tracked: {patterns}")
        if exercises:
            print(f"  Exercises suggested: {len(exercises)}")

        print(f"  [{'PASS' if ok else 'FAIL'}]")
        if not ok:
            all_pass = False

    return all_pass


def test_analyzer_no_audio():
    """Test phoneme analyzer with mock data (no audio file needed)."""
    print(f"\n{SEP}")
    print("  PHONEME ANALYZER TEST — text-only (no audio)")
    print(SEP)

    analyzer = PhonemeAnalyzer()

    # Simulate a TranscriptionResult-like object
    class MockWord:
        def __init__(self, word, start, end, prob):
            self.word = word
            self.start = start
            self.end = end
            self.probability = prob

    class MockTranscript:
        def __init__(self, text, words, lang):
            self.text = text
            self.words = words
            self.language = lang

    # Test English path (no audio analysis needed)
    result = analyzer._analyze_english(
        recognized="open broser",   # typo in recognized
        reference="open browser",
        word_timestamps=[
            MockWord("open", 0.0, 0.5, 0.95),
            MockWord("broser", 0.5, 1.0, 0.40),  # low confidence
        ],
    )

    errors = result["character_errors"]
    clarity = result["low_clarity"]
    ok = len(errors) > 0 or len(clarity) > 0

    print(f"\n  English 'open broser' vs 'open browser':")
    print(f"  Errors:    {len(errors)} character errors")
    print(f"  Clarity:   {len(clarity)} low-confidence words")
    print(f"  [{'PASS' if ok else 'FAIL'}]")

    return ok


def main():
    print("\n" + SEP)
    print("  VoxBridge AI - Therapy Module Test Suite")
    print(SEP)

    results = {
        "Lexicon":           test_lexicon(),
        "Alignment":         test_alignment(),
        "Feedback Engine":   test_feedback_engine(),
        "Phoneme Analyzer":  test_analyzer_no_audio(),
    }

    print(f"\n{SEP}")
    print("  SUMMARY")
    print(SEP)
    all_ok = True
    for name, ok in results.items():
        status = "PASS" if ok else "FAIL"
        print(f"  [{status}] {name}")
        if not ok:
            all_ok = False

    print()
    if all_ok:
        print("  All therapy module tests passed.")
    else:
        print("  Some tests failed. Check output above.")
    print(SEP + "\n")
    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
