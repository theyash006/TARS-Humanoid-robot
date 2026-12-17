"""Physical push-button controller supporting short press (wake) and long press (E-stop)."""

import logging
import threading
import time
from typing import Callable, Optional

logger = logging.getLogger(__name__)

try:
    import RPi.GPIO as GPIO
    HARDWARE_AVAILABLE = True
except Exception:
    HARDWARE_AVAILABLE = False


class PushButton:
    def __init__(
        self,
        pin: int,
        on_short_press: Callable[[], None],
        on_long_press: Callable[[], None],
        long_press_sec: float = 1.5,
    ):
        self.pin = pin
        self.on_short_press = on_short_press
        self.on_long_press = on_long_press
        self.long_press_sec = long_press_sec
        self._stop_event = threading.Event()
        self._thread: Optional[threading.Thread] = None

        if HARDWARE_AVAILABLE:
            try:
                GPIO.setmode(GPIO.BCM)
                GPIO.setup(self.pin, GPIO.IN, pull_up_down=GPIO.PUD_UP)
                self._thread = threading.Thread(target=self._poll_loop, daemon=True)
                self._thread.start()
                logger.info("Push button monitoring started on GPIO %d", self.pin)
            except Exception as exc:
                logger.warning("GPIO button setup failed: %s", exc)
        else:
            logger.info("RPi.GPIO unavailable; button running in simulation mode.")

    def _poll_loop(self) -> None:
        while not self._stop_event.is_set():
            if GPIO.input(self.pin) == GPIO.LOW:
                pressed_at = time.monotonic()
                triggered_long = False
                while GPIO.input(self.pin) == GPIO.LOW and not self._stop_event.is_set():
                    if time.monotonic() - pressed_at >= self.long_press_sec:
                        triggered_long = True
                        self.on_long_press()
                        # Wait until button release
                        while GPIO.input(self.pin) == GPIO.LOW and not self._stop_event.is_set():
                            time.sleep(0.05)
                        break
                    time.sleep(0.02)
                if not triggered_long and (time.monotonic() - pressed_at) >= 0.05:
                    self.on_short_press()
            time.sleep(0.03)

    def cleanup(self) -> None:
        self._stop_event.set()
        if HARDWARE_AVAILABLE:
            try:
                GPIO.cleanup(self.pin)
            except Exception:
                pass
