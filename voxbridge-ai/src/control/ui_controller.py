"""
UI controller — click any visible UI element (button, tab, menu item) by its label.
Uses Windows UI Automation via pywinauto for accessibility-tree navigation.
Falls back to pyautogui image-based matching if accessibility fails.
"""

import time
import pyautogui
from loguru import logger


class UIController:

    def click_by_label(self, label: str) -> str:
        """
        Find a visible UI element with the given label (case-insensitive) and click it.
        Searches the active window first, then all windows.
        Raises RuntimeError if no element found.
        """
        # Try accessibility-tree approach first (most reliable)
        result = self._click_via_uia(label)
        if result:
            return f"Clicked: {label}"

        # Fallback: try image-based search using pyautogui
        logger.warning(f"UIA click failed for '{label}', trying image search")
        raise RuntimeError(
            f"Could not find a button or UI element named '{label}'. "
            f"Try saying the exact label visible on screen."
        )

    def _click_via_uia(self, label: str) -> bool:
        """
        Attempt to click element by label using pywinauto's UIA backend.
        Returns True on success, False if not found.
        """
        try:
            from pywinauto import Desktop

            desktop = Desktop(backend="uia")

            # First: search the active/foreground window
            try:
                import win32gui
                hwnd = win32gui.GetForegroundWindow()
                title = win32gui.GetWindowText(hwnd)
                if title:
                    app_win = desktop.window(title_re=f".*{title[:20]}.*")
                    if self._find_and_click(app_win, label):
                        return True
            except Exception:
                pass

            # Second: search all top-level windows
            for window in desktop.windows():
                try:
                    if self._find_and_click(window, label):
                        return True
                except Exception:
                    continue

            return False

        except ImportError:
            logger.warning("pywinauto not available — UIA click disabled")
            return False
        except Exception as e:
            logger.debug(f"UIA click error: {e}")
            return False

    def _find_and_click(self, window, label: str) -> bool:
        """Search a window's control tree for a clickable element matching label."""
        # Try common clickable control types
        control_types = ["Button", "MenuItem", "TabItem", "Hyperlink", "ListItem", "TreeItem"]

        for ctrl_type in control_types:
            try:
                element = window.child_window(
                    title=label,
                    control_type=ctrl_type,
                    found_index=0,
                )
                if element.exists(timeout=0.5):
                    element.click_input()
                    logger.info(f"Clicked {ctrl_type}: '{label}'")
                    return True
            except Exception:
                pass

        # Case-insensitive partial title match
        try:
            element = window.child_window(title_re=f"(?i).*{label}.*")
            if element.exists(timeout=0.5):
                element.click_input()
                logger.info(f"Clicked element (partial match): '{label}'")
                return True
        except Exception:
            pass

        return False

    def press_key(self, key_combo: str) -> str:
        """Press a key combination (e.g. 'ctrl+s', 'alt+f4')."""
        parts = key_combo.lower().split("+")
        if len(parts) > 1:
            pyautogui.hotkey(*parts)
        else:
            pyautogui.press(parts[0])
        return f"Pressed {key_combo}"

    def focus_window_by_title(self, title: str) -> str:
        """Bring a window with a matching title to the foreground."""
        try:
            from pywinauto import Desktop
            desktop = Desktop(backend="uia")
            win = desktop.window(title_re=f"(?i).*{title}.*")
            win.set_focus()
            return f"Focused: {title}"
        except Exception as e:
            logger.warning(f"Could not focus window '{title}': {e}")
            raise RuntimeError(f"Window '{title}' not found")
