"""
Exercise loader -- loads and serves exercises from JSON files.
Supports filtering by level, language, type, and is_also_command flag.
"""

import json
import os
import random
from loguru import logger


EXERCISES_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "data", "exercises")


class ExerciseLoader:
    def __init__(self):
        self._cache: dict[str, list[dict]] = {}
        # Flat index from exercise id -> exercise dict for O(1) get_by_id lookups.
        self._id_index: dict[str, dict] = {}
        self._load_all()

    def _load_all(self):
        if not os.path.isdir(EXERCISES_DIR):
            logger.warning(f"Exercises directory not found: {EXERCISES_DIR}")
            return

        for fname in sorted(os.listdir(EXERCISES_DIR)):
            if not fname.endswith(".json"):
                continue
            path = os.path.join(EXERCISES_DIR, fname)
            try:
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                lang = data.get("language", "unknown")
                level = data.get("level", 1)
                exercises = data.get("exercises", [])
                # Annotate each exercise with its file-level metadata
                for ex in exercises:
                    ex.setdefault("language", lang)
                    ex.setdefault("level", level)
                    # Populate the ID index; log a warning for duplicates so
                    # exercise JSON files stay easy to audit.
                    ex_id = ex.get("id")
                    if ex_id:
                        if ex_id in self._id_index:
                            logger.warning(
                                f"Duplicate exercise id '{ex_id}' in {fname} "
                                f"(first seen in earlier file) -- later entry ignored."
                            )
                        else:
                            self._id_index[ex_id] = ex

                key = fname.replace(".json", "")
                self._cache[key] = exercises
                logger.info(f"Loaded {len(exercises)} exercises from {fname}")
            except Exception as e:
                logger.warning(f"Failed to load {fname}: {e}")

    def get_exercises(
        self,
        language: str | None = None,
        level: int | None = None,
        exercise_type: str | None = None,
        commands_only: bool = False,
        limit: int = 10,
        shuffle: bool = True,
    ) -> list[dict]:
        """Return a filtered list of exercises."""
        all_exercises: list[dict] = []
        for exercises in self._cache.values():
            all_exercises.extend(exercises)

        filtered = all_exercises

        if language:
            # Match language prefix so "zh" matches "zh-TW"
            filtered = [e for e in filtered if e.get("language", "").startswith(language)]
        if level is not None:
            filtered = [e for e in filtered if e.get("level") == level]
        if exercise_type:
            filtered = [e for e in filtered if e.get("type") == exercise_type]
        if commands_only:
            filtered = [e for e in filtered if e.get("is_also_command")]

        if shuffle:
            random.shuffle(filtered)

        return filtered[:limit]

    def get_by_id(self, exercise_id: str) -> dict | None:
        """Return an exercise by its ID in O(1) time."""
        return self._id_index.get(exercise_id)

    def get_command_exercises(self, language: str = "zh", limit: int = 10) -> list[dict]:
        """Get exercises that double as voice commands -- the therapeutic loop."""
        return self.get_exercises(language=language, commands_only=True, shuffle=True, limit=limit)

    @property
    def total_count(self) -> int:
        return sum(len(v) for v in self._cache.values())
