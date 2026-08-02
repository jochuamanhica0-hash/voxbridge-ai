"""
Intent parser — maps raw transcribed text to a command + controller + args.

Resolution order:
  1. Exact match against COMMANDS dict
  2. Regex match against DYNAMIC_COMMAND_PATTERNS (go to cell A5, enter value 200, etc.)
  3. Fuzzy match (difflib) against COMMANDS keys — handles minor ASR errors
  4. Fallback: route to DictationController (type whatever was said)

After parsing, execute() routes to the correct controller and calls the right method.
"""

import re
import difflib
from loguru import logger

from src.control.command_registry import COMMANDS, DYNAMIC_COMMAND_PATTERNS


class IntentParser:
    def __init__(self):
        self._system = None
        self._word = None
        self._excel = None
        self._ppt = None
        self._ui = None
        self._dictation = None

    # ── Lazy-load controllers (so failed imports don't crash startup) ──────────

    def _get_system(self):
        if self._system is None:
            from src.control.system_controller import SystemController
            self._system = SystemController()
        return self._system

    def _get_word(self):
        if self._word is None:
            try:
                from src.control.office_controller import WordController
                self._word = WordController()
            except Exception as e:
                logger.warning(f"WordController unavailable: {e}")
        return self._word

    def _get_excel(self):
        if self._excel is None:
            try:
                from src.control.office_controller import ExcelController
                self._excel = ExcelController()
            except Exception as e:
                logger.warning(f"ExcelController unavailable: {e}")
        return self._excel

    def _get_ppt(self):
        if self._ppt is None:
            try:
                from src.control.office_controller import PowerPointController
                self._ppt = PowerPointController()
            except Exception as e:
                logger.warning(f"PowerPointController unavailable: {e}")
        return self._ppt

    def _get_ui(self):
        if self._ui is None:
            from src.control.ui_controller import UIController
            self._ui = UIController()
        return self._ui

    def _get_dictation(self):
        if self._dictation is None:
            from src.control.dictation_controller import DictationController
            self._dictation = DictationController()
        return self._dictation

    # ── Parsing ───────────────────────────────────────────────────────────────

    def parse(self, text: str) -> dict | None:
        """
        Parse text into an intent dict, or None if it should be treated as dictation.
        Returns: {action, controller, args, raw_text} or None
        """
        normalized = text.strip().lower()

        # 1. Exact match
        if normalized in COMMANDS:
            cmd = COMMANDS[normalized].copy()
            cmd["raw_text"] = text
            logger.debug(f"Exact match: '{normalized}' -> {cmd['action']}")
            return cmd

        # 2. Dynamic pattern match (regex)
        dynamic = self._match_dynamic(text)
        if dynamic:
            logger.debug(f"Dynamic match: '{text}' -> {dynamic['action']}")
            return dynamic

        # 3. Fuzzy match (handles minor STT errors like "opan browser" -> "open browser")
        keys = list(COMMANDS.keys())
        matches = difflib.get_close_matches(normalized, keys, n=1, cutoff=0.70)
        if matches:
            cmd = COMMANDS[matches[0]].copy()
            cmd["raw_text"] = text
            logger.debug(f"Fuzzy match: '{normalized}' ~> '{matches[0]}' -> {cmd['action']}")
            return cmd

        # 4. Keyword scan for partial matches (handles "open the browser" -> "open browser")
        for pattern, cmd in COMMANDS.items():
            pattern_words = pattern.split()
            if len(pattern_words) >= 2:
                if all(w in normalized for w in pattern_words):
                    result = cmd.copy()
                    result["raw_text"] = text
                    logger.debug(f"Keyword match: '{normalized}' -> '{pattern}' -> {cmd['action']}")
                    return result

        # No match found — will be treated as dictation
        logger.debug(f"No command match for: '{text}' — will dictate")
        return None

    def _match_dynamic(self, text: str) -> dict | None:
        """Match regex-based dynamic commands and extract arguments."""
        text_lower = text.strip().lower()
        for pattern_def in DYNAMIC_COMMAND_PATTERNS:
            match = re.search(pattern_def["pattern"], text_lower, re.IGNORECASE)
            if match:
                arg_value = match.group(pattern_def["group"]).strip()
                return {
                    "action": pattern_def["action"],
                    "controller": pattern_def["controller"],
                    "args": {pattern_def["arg_name"]: arg_value},
                    "raw_text": text,
                }
        return None

    # ── Execution ─────────────────────────────────────────────────────────────

    def execute(self, intent: dict, raw_text: str = "") -> str:
        """
        Route intent to the correct controller and execute.
        Returns a description of the action taken.
        """
        action = intent["action"]
        controller_name = intent["controller"]
        args = intent.get("args", {})

        try:
            controller_obj = self._resolve_controller(controller_name)
            if controller_obj is None:
                return f"Controller '{controller_name}' not available"

            # Get the method from the controller
            method = getattr(controller_obj, action, None)
            if method is None:
                return f"Action '{action}' not found on {controller_name}"

            result = method(**args)
            return result or f"{action}({', '.join(f'{k}={v}' for k, v in args.items())})"

        except Exception as e:
            logger.error(f"Execution failed [{controller_name}.{action}({args})]: {e}")
            raise

    def _resolve_controller(self, name: str):
        mapping = {
            "system":       self._get_system,
            "office_word":  self._get_word,
            "office_excel": self._get_excel,
            "office_ppt":   self._get_ppt,
            "ui":           self._get_ui,
            "dictation":    self._get_dictation,
        }
        getter = mapping.get(name)
        return getter() if getter else None
