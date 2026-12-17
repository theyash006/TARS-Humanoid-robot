"""PAM8403-safe audio output and Text-to-Speech (TTS) controller."""

import logging
import shutil
import subprocess

logger = logging.getLogger(__name__)


class AudioOutput:
    def __init__(self, audio_cfg: dict):
        self.max_vol = int(audio_cfg.get("max_volume_percent", 35))
        self.rate = int(audio_cfg.get("speech_rate_wpm", 155))
        preferred = audio_cfg.get("tts_engine", "espeak-ng")
        self.engine = preferred if shutil.which(preferred) else ("espeak" if shutil.which("espeak") else None)
        self.apply_volume_cap()

    def apply_volume_cap(self) -> None:
        """Clamp ALSA master volume to protect an 8Ω 0.5W speaker driven by PAM8403."""
        if not shutil.which("amixer"):
            return
        safe_pct = max(5, min(self.max_vol, 100))
        for control in ("PCM", "Master", "Headphone"):
            res = subprocess.run(
                ["amixer", "sset", control, f"{safe_pct}%"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=False,
            )
            if res.returncode == 0:
                logger.info("Audio volume capped to %d%% on ALSA control '%s'", safe_pct, control)
                return

    def speak(self, text: str) -> None:
        if not text:
            return
        logger.info("[TTS <=%d%%] %s", self.max_vol, text)
        if not self.engine:
            print(f"TARS-X: {text}")
            return
        try:
            subprocess.run(
                [self.engine, "-s", str(self.rate), text],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=False,
            )
        except Exception as exc:
            logger.error("TTS playback failed: %s", exc)
