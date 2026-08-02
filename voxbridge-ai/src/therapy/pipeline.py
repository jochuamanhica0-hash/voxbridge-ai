"""
Therapy pipeline — orchestrates PhonemeAnalyzer + FeedbackEngine.
Called by the WebSocket server for every audio utterance (Path B).

Input:  audio_path, TranscriptionResult, reference_text
Output: {guidance, exercises, identified_patterns, character_errors, tone_errors}
"""

from loguru import logger
from src.therapy.phoneme_analyzer import PhonemeAnalyzer
from src.therapy.feedback_engine import FeedbackEngine


class TherapyPipeline:
    def __init__(self, cfg: dict = None):
        self._analyzer = PhonemeAnalyzer()
        self._feedback = FeedbackEngine()

    def analyze(
        self,
        audio_path: str,
        transcription_result,   # TranscriptionResult from Transcriber
        reference_text: str,
    ) -> dict | None:
        """
        Run the full therapy analysis pipeline.
        Returns None if there is nothing meaningful to report.
        """
        if not reference_text or not transcription_result:
            return None

        recognized = transcription_result.text or ""
        language = transcription_result.language or "zh"
        word_timestamps = transcription_result.words or []

        try:
            # Phoneme analysis
            analysis = self._analyzer.analyze(
                audio_path=audio_path,
                recognized_text=recognized,
                reference_text=reference_text,
                word_timestamps=word_timestamps,
            )

            # Feedback generation
            feedback = self._feedback.generate(
                character_errors=analysis["character_errors"],
                tone_errors=analysis["tone_errors"],
                low_clarity=analysis["low_clarity"],
                language=language,
            )

            # Merge for WebSocket response
            return {
                "guidance":            feedback["guidance"],
                "exercises":           feedback["exercises"],
                "identified_patterns": feedback["identified_patterns"],
                "identified_errors":   analysis["character_errors"],
                "tone_errors":         analysis["tone_errors"],
                "low_clarity":         analysis["low_clarity"],
                "language":            language,
            }

        except Exception as e:
            logger.error(f"Therapy pipeline error: {e}")
            return None
