"""
Test script for the voice control layer.
Tests command parsing without requiring audio input.

Usage:
    python scripts/test_commands.py
    python scripts/test_commands.py --execute   # Actually run the commands (moves mouse etc.)
"""

import sys
import os
import argparse

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.control.intent_parser import IntentParser


def run_parse_tests():
    parser = IntentParser()

    test_cases = [
        # (input_text, expected_action, expected_controller)
        ("open browser",                "open_app",       "system"),
        ("open the browser",            "open_app",       "system"),
        ("opan browser",                "open_app",       "system"),    # typo
        ("volume up",                   "volume_change",  "system"),
        ("音量增大",                      "volume_change",  "system"),    # Mandarin
        ("go to cell A5",               "go_to_cell",     "office_excel"),
        ("enter value 250",             "enter_value",    "office_excel"),
        ("bold this",                   "bold",           "office_word"),
        ("next slide",                  "next_slide",     "office_ppt"),
        ("click OK",                    "click_by_label", "ui"),
        ("click Cancel",                "click_by_label", "ui"),
        ("type hello world",            "dictate",        "dictation"),
        ("scroll down",                 "scroll",         "system"),
        ("take screenshot",             "screenshot",     "system"),
        ("save file",                   "press_key",      "system"),
        ("保存",                         "press_key",      "system"),    # Mandarin save
        ("打开浏览器",                    "open_app",       "system"),   # Mandarin open browser
        ("下一张幻灯片",                  "next_slide",     "office_ppt"), # Mandarin next slide
        ("something random xyz 123",    None,             None),        # -> dictation
    ]

    print("\n" + "=" * 70)
    print("  VoxBridge AI - Command Parser Test")
    print("=" * 70 + "\n")

    passed = 0
    failed = 0

    for text, expected_action, expected_controller in test_cases:
        intent = parser.parse(text)

        if expected_action is None:
            # Expect dictation fallback (None)
            ok = intent is None
        else:
            ok = (
                intent is not None
                and intent.get("action") == expected_action
                and intent.get("controller") == expected_controller
            )

        status = "PASS" if ok else "FAIL"
        if ok:
            passed += 1
        else:
            failed += 1

        if intent:
            got = f"{intent['controller']}.{intent['action']}({intent.get('args', {})})"
        else:
            got = "[DICTATION]"

        expected_str = f"{expected_controller}.{expected_action}" if expected_action else "[DICTATION]"
        print(f"  [{status}] \"{text}\"")
        print(f"         Expected: {expected_str}")
        print(f"         Got:      {got}")
        print()

    print("=" * 70)
    print(f"  Results: {passed} passed, {failed} failed out of {len(test_cases)} tests")
    print("=" * 70 + "\n")
    return failed == 0


def run_execution_test():
    """Actually executes a safe subset of commands. Run with --execute flag."""
    from src.control.system_controller import SystemController
    ctrl = SystemController()

    print("\n  Running execution tests (safe commands only)...")
    print("  Watch: volume will briefly change, screenshot will be saved.\n")

    tests = [
        ("Volume up +10%",        lambda: ctrl.volume_change(10)),
        ("Volume down -10%",      lambda: ctrl.volume_change(-10)),
        ("Screenshot",            lambda: ctrl.screenshot()),
        ("Press Ctrl+End",        lambda: ctrl.press_key("ctrl+end")),
    ]

    for name, fn in tests:
        try:
            result = fn()
            print(f"  [OK] {name}: {result}")
        except Exception as e:
            print(f"  [ERR] {name}: {e}")

    print()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--execute", action="store_true",
                        help="Also run safe execution tests (moves volume, takes screenshot)")
    args = parser.parse_args()

    ok = run_parse_tests()

    if args.execute:
        run_execution_test()

    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
