"""
Lexicon — converts Chinese text to pinyin with tone numbers.
Used by the phoneme analyzer to compare what the user said vs. what was expected.

Example:
    text_to_pinyin("打开浏览器")
    -> [
        {"char": "打", "pinyin": "da",   "tone": 3, "tone_pinyin": "da3"},
        {"char": "开", "pinyin": "kai",  "tone": 1, "tone_pinyin": "kai1"},
        {"char": "浏", "pinyin": "liu",  "tone": 2, "tone_pinyin": "liu2"},
        {"char": "览", "pinyin": "lan",  "tone": 3, "tone_pinyin": "lan3"},
        {"char": "器", "pinyin": "qi",   "tone": 4, "tone_pinyin": "qi4"},
       ]
"""

import difflib
import re
from pypinyin import pinyin, lazy_pinyin, Style
from loguru import logger


def text_to_pinyin(text: str) -> list[dict]:
    """
    Convert Chinese text to a list of character-level pinyin dicts.
    Non-Chinese characters (ASCII, punctuation) are included with tone=0.
    """
    result = []
    # Strip spaces — Chinese doesn't use them between characters
    chars = list(text.strip())

    try:
        # Style.TONE3 returns pinyin with tone number appended: "da3", "kai1"
        tone3_list = pinyin(text, style=Style.TONE3, heteronym=False)
        # lazy_pinyin returns bare pinyin without tones: "da", "kai"
        plain_list = lazy_pinyin(text)
    except Exception as e:
        logger.warning(f"pypinyin failed for '{text}': {e}")
        return [{"char": c, "pinyin": c, "tone": 0, "tone_pinyin": c} for c in chars]

    for i, char in enumerate(chars):
        if i >= len(tone3_list):
            break

        tone3_str = tone3_list[i][0] if tone3_list[i] else char
        plain_str = plain_list[i] if i < len(plain_list) else char

        # Extract tone number from the last character of tone3 string
        tone_num = 5  # neutral/unspecified default
        if tone3_str and tone3_str[-1].isdigit():
            tone_num = int(tone3_str[-1])
            bare = tone3_str[:-1]
        else:
            bare = tone3_str

        result.append({
            "char": char,
            "pinyin": plain_str,
            "tone": tone_num,
            "tone_pinyin": tone3_str,
        })

    return result


def is_mandarin_char(char: str) -> bool:
    """Return True if the character is a CJK (Chinese) character."""
    return bool(re.match(r"[\u4e00-\u9fff\u3400-\u4dbf]", char))


def is_mandarin_text(text: str) -> bool:
    """Return True if more than half the characters are Chinese."""
    if not text:
        return False
    cjk_count = sum(1 for c in text if is_mandarin_char(c))
    return cjk_count > len(text) / 2


def align_pinyin(reference_text: str, recognized_text: str) -> list[dict]:
    """
    Align reference and recognized text at the character level.
    Returns a list of alignment dicts for error analysis.

    Each dict:
        {char_ref, char_rec, pinyin_ref, pinyin_rec, tone_ref, tone_rec, match}
    """
    ref_chars = [c for c in reference_text if is_mandarin_char(c)]
    rec_chars = [c for c in recognized_text if is_mandarin_char(c)]

    ref_pinyin = text_to_pinyin("".join(ref_chars))
    rec_pinyin = text_to_pinyin("".join(rec_chars))

    alignments = []
    matcher = difflib.SequenceMatcher(None, ref_chars, rec_chars)

    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                ri = i1 + k
                rj = j1 + k
                alignments.append({
                    "type": "match",
                    "char_ref": ref_chars[ri] if ri < len(ref_chars) else "",
                    "char_rec": rec_chars[rj] if rj < len(rec_chars) else "",
                    "pinyin_ref": ref_pinyin[ri]["tone_pinyin"] if ri < len(ref_pinyin) else "",
                    "pinyin_rec": rec_pinyin[rj]["tone_pinyin"] if rj < len(rec_pinyin) else "",
                    "tone_ref": ref_pinyin[ri]["tone"] if ri < len(ref_pinyin) else 0,
                    "tone_rec": rec_pinyin[rj]["tone"] if rj < len(rec_pinyin) else 0,
                })
        elif tag == "replace":
            for k in range(max(i2 - i1, j2 - j1)):
                ri = i1 + k
                rj = j1 + k
                alignments.append({
                    "type": "substitution",
                    "char_ref": ref_chars[ri] if ri < len(ref_chars) else "",
                    "char_rec": rec_chars[rj] if rj < len(rec_chars) else "",
                    "pinyin_ref": ref_pinyin[ri]["tone_pinyin"] if ri < len(ref_pinyin) else "",
                    "pinyin_rec": rec_pinyin[rj]["tone_pinyin"] if rj < len(rec_pinyin) else "",
                    "tone_ref": ref_pinyin[ri]["tone"] if ri < len(ref_pinyin) else 0,
                    "tone_rec": rec_pinyin[rj]["tone"] if rj < len(rec_pinyin) else 0,
                })
        elif tag == "delete":
            for k in range(i1, i2):
                alignments.append({
                    "type": "omission",
                    "char_ref": ref_chars[k] if k < len(ref_chars) else "",
                    "char_rec": "",
                    "pinyin_ref": ref_pinyin[k]["tone_pinyin"] if k < len(ref_pinyin) else "",
                    "pinyin_rec": "",
                    "tone_ref": ref_pinyin[k]["tone"] if k < len(ref_pinyin) else 0,
                    "tone_rec": 0,
                })
        elif tag == "insert":
            for k in range(j1, j2):
                alignments.append({
                    "type": "insertion",
                    "char_ref": "",
                    "char_rec": rec_chars[k] if k < len(rec_chars) else "",
                    "pinyin_ref": "",
                    "pinyin_rec": rec_pinyin[k]["tone_pinyin"] if k < len(rec_pinyin) else "",
                    "tone_ref": 0,
                    "tone_rec": rec_pinyin[k]["tone"] if k < len(rec_pinyin) else 0,
                })

    return alignments
