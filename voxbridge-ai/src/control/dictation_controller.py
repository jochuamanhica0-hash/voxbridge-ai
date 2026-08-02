"""
Dictation controller — injects transcribed text into whatever application has keyboard focus.
Uses clipboard-paste for speed and reliability (avoids pyautogui character-by-character typing).
"""

import time
import pyperclip
import pyautogui
from loguru import logger


class DictationController:

    def dictate(self, text: str) -> str:
        """
        Inject text into the currently focused application via clipboard paste.
        Preserves the original clipboard content after injection.
        """
        if not text or not text.strip():
            return "Nothing to dictate"

        # Save original clipboard
        try:
            original = pyperclip.paste()
        except Exception:
            original = ""

        try:
            # Copy text to clipboard
            pyperclip.copy(text)
            time.sleep(0.05)  # Brief wait for clipboard to settle

            # Paste into focused field
            pyautogui.hotkey("ctrl", "v")
            time.sleep(0.05)

            logger.info(f"Dictated: '{text[:50]}{'...' if len(text) > 50 else ''}'")
            return f"Typed: {text}"

        finally:
            # Restore original clipboard (small delay so the paste completes first)
            time.sleep(0.1)
            try:
                pyperclip.copy(original)
            except Exception:
                pass

    def dictate_with_newline(self, text: str) -> str:
        """Dictate text and press Enter afterward."""
        result = self.dictate(text)
        pyautogui.press("enter")
        return result + " + Enter"

    def clear_field(self) -> str:
        """Select all text in the current field and delete it."""
        pyautogui.hotkey("ctrl", "a")
        time.sleep(0.05)
        pyautogui.press("delete")
        return "Field cleared"
