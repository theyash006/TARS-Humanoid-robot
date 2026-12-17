"""Microphone capture and cloud Speech-to-Text wrapper."""

import logging

logger = logging.getLogger(__name__)

try:
    import speech_recognition as sr
    SR_AVAILABLE = True
except Exception:
    SR_AVAILABLE = False


class SpeechRecognizer:
    """Uses a USB microphone (recommended) or configured ALSA/BlueZ HFP input."""

    def __init__(self):
        self.recognizer = sr.Recognizer() if SR_AVAILABLE else None

    def listen(self, timeout: int = 5, phrase_time_limit: int = 8) -> str:
        if self.recognizer is None:
            logger.warning("SpeechRecognition library not installed.")
            return ""
        try:
            with sr.Microphone() as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=0.4)
                logger.info("Listening for voice command...")
                audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
            text = self.recognizer.recognize_google(audio)
            logger.info("Recognized speech: %s", text)
            return text.strip()
        except Exception as exc:
            logger.debug("Speech capture/recognition did not return text: %s", exc)
            return ""
