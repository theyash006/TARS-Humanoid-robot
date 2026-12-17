"""Voice assistant orchestrator connecting STT, movement commands, Cloud AI, and TTS."""

import logging
from tars_x.speech_recognition import SpeechRecognizer
from tars_x.ai_brain import AIBrain
from tars_x.audio import AudioOutput

logger = logging.getLogger(__name__)


class VoiceAssistant:
    def __init__(self, display, walker, audio_cfg: dict, ai_cfg: dict):
        self.display = display
        self.walker = walker
        self.stt = SpeechRecognizer()
        self.brain = AIBrain(ai_cfg)
        self.audio = AudioOutput(audio_cfg)

    def process_text(self, text: str) -> None:
        """Handle either a direct movement command or a conversational AI prompt."""
        cmd = text.lower().strip()
        if not cmd:
            return

        if "forward" in cmd or "walk" in cmd:
            self.display.show_state("WALKING", "FORWARD")
            self.audio.speak("Moving forward.")
            self.walker.step_forward(2)
            self.display.show_state("ONLINE")
        elif "backward" in cmd or "back" in cmd:
            self.display.show_state("WALKING", "BACKWARD")
            self.audio.speak("Stepping back.")
            self.walker.step_backward(2)
            self.display.show_state("ONLINE")
        elif "left" in cmd:
            self.display.show_state("WALKING", "TURN LEFT")
            self.audio.speak("Turning left.")
            self.walker.turn_left(2)
            self.display.show_state("ONLINE")
        elif "right" in cmd:
            self.display.show_state("WALKING", "TURN RIGHT")
            self.audio.speak("Turning right.")
            self.walker.turn_right(2)
            self.display.show_state("ONLINE")
        elif "fold" in cmd and "unfold" not in cmd:
            self.display.show_state("WALKING", "FOLDING")
            self.walker.fold()
            self.display.show_state("ONLINE")
        elif "unfold" in cmd or "stand" in cmd:
            self.display.show_state("WALKING", "STANDING")
            self.walker.unfold()
            self.display.show_state("ONLINE")
        elif "stop" in cmd:
            self.walker.stand()
            self.audio.speak("Stopping.")
            self.display.show_state("ONLINE")
        else:
            self.display.show_state("THINKING")
            reply = self.brain.ask(text)
            self.display.show_state("SPEAKING")
            self.audio.speak(reply)
            self.display.show_state("ONLINE")

    def listen_and_respond(self) -> None:
        self.display.show_state("LISTENING")
        spoken = self.stt.listen()
        if not spoken:
            self.display.show_state("ONLINE")
            return
        self.process_text(spoken)
