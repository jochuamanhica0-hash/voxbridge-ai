"""
System controller -- OS-level voice commands on Windows.
Handles: app launching, volume, window management, scrolling, keyboard shortcuts, screenshots.
"""

import os
import subprocess
import time
import pyautogui
import win32gui
import win32con
from loguru import logger


# Failsafe ON: moving the mouse to the top-left corner aborts pyautogui actions.
# This is a safety net -- do NOT disable in production.
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.05  # Small pause between actions (prevents too-fast input)


class SystemController:

    # Application Control

    def open_app(self, app: str) -> str:
        """Open an application by name or path."""
        known = {
            "chrome":     r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            "firefox":    r"C:\Program Files\Mozilla Firefox\firefox.exe",
            "notepad":    "notepad.exe",
            "winword":    r"C:\Program Files\Microsoft Office\root\Office16\WINWORD.EXE",
            "excel":      r"C:\Program Files\Microsoft Office\root\Office16\EXCEL.EXE",
            "powerpnt":   r"C:\Program Files\Microsoft Office\root\Office16\POWERPNT.EXE",
            "explorer":   "explorer.exe",
            "calc":       "calc.exe",
            "taskmgr":    "taskmgr.exe",
            "wt":         "wt.exe",
            "ms-settings:": "ms-settings:",
        }

        target = known.get(app.lower(), app)

        try:
            subprocess.Popen(target, shell=True)
            logger.info(f"Opened: {app}")
            return f"Opened {app}"
        except Exception as e:
            logger.error(f"Failed to open {app}: {e}")
            raise RuntimeError(f"Could not open {app}: {e}")

    # Window Management

    def minimize_window(self) -> str:
        hwnd = win32gui.GetForegroundWindow()
        win32gui.ShowWindow(hwnd, win32con.SW_MINIMIZE)
        return "Window minimized"

    def maximize_window(self) -> str:
        hwnd = win32gui.GetForegroundWindow()
        win32gui.ShowWindow(hwnd, win32con.SW_MAXIMIZE)
        return "Window maximized"

    def close_window(self) -> str:
        pyautogui.hotkey("alt", "F4")
        return "Window closed"

    def switch_window(self) -> str:
        pyautogui.keyDown("alt")
        pyautogui.press("tab")
        pyautogui.keyUp("alt")
        return "Switched window"

    def next_window(self) -> str:
        return self.switch_window()

    def snap_left(self) -> str:
        pyautogui.hotkey("win", "left")
        return "Snapped left"

    def snap_right(self) -> str:
        pyautogui.hotkey("win", "right")
        return "Snapped right"

    # Tab Navigation

    def next_tab(self) -> str:
        pyautogui.hotkey("ctrl", "tab")
        return "Next tab"

    def prev_tab(self) -> str:
        pyautogui.hotkey("ctrl", "shift", "tab")
        return "Previous tab"

    def close_tab(self) -> str:
        pyautogui.hotkey("ctrl", "w")
        return "Tab closed"

    def new_tab(self) -> str:
        pyautogui.hotkey("ctrl", "t")
        return "New tab opened"

    def reopen_tab(self) -> str:
        pyautogui.hotkey("ctrl", "shift", "t")
        return "Reopened last tab"

    # Scrolling

    def scroll(self, direction: str, amount: int = 3) -> str:
        if direction == "down":
            pyautogui.scroll(-amount * 100)
        elif direction == "up":
            pyautogui.scroll(amount * 100)
        elif direction == "top":
            pyautogui.hotkey("ctrl", "Home")
        elif direction == "bottom":
            pyautogui.hotkey("ctrl", "End")
        return f"Scrolled {direction}"

    # Mouse

    def click(self, button: str = "left") -> str:
        pyautogui.click(button=button)
        return f"{button} click"

    def double_click(self) -> str:
        pyautogui.doubleClick()
        return "Double click"

    # Volume

    def volume_change(self, delta: int) -> str:
        """Adjust volume by simulating media keys (+-10 = 5 key presses)."""
        presses = max(1, abs(delta) // 2)
        key = "volumeup" if delta > 0 else "volumedown"
        pyautogui.press(key, presses=presses)
        direction = "up" if delta > 0 else "down"
        return f"Volume {direction} ({abs(delta)}%)"

    def volume_mute(self) -> str:
        pyautogui.press("volumemute")
        return "Volume muted/unmuted"

    # Keyboard Shortcuts

    def press_key(self, key: str) -> str:
        """
        Press a key or key combination.
        Examples: "enter", "ctrl+s", "alt+left", "ctrl+shift+tab"
        """
        if "+" in key:
            parts = key.lower().split("+")
            pyautogui.hotkey(*parts)
        else:
            pyautogui.press(key.lower())
        return f"Pressed {key}"

    # System

    def screenshot(self) -> str:
        desktop = os.path.join(os.path.expanduser("~"), "Desktop")
        filename = os.path.join(desktop, f"voxbridge_{int(time.time())}.png")
        pyautogui.screenshot(filename)
        logger.info(f"Screenshot saved: {filename}")
        return "Screenshot saved to Desktop"

    def lock_screen(self) -> str:
        pyautogui.hotkey("win", "l")
        return "Screen locked"

    def sleep_pc(self) -> str:
        subprocess.run("rundll32.exe powrprof.dll,SetSuspendState 0,1,0", shell=True)
        return "Going to sleep"
