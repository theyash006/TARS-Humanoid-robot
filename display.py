"""0.96-inch SSD1306 OLED UI with status bar, operating states, and animated TARS eyes."""

import logging
from typing import Dict

logger = logging.getLogger(__name__)

try:
    import board
    import busio
    import adafruit_ssd1306
    from PIL import Image, ImageDraw
    HARDWARE_AVAILABLE = True
except Exception:
    HARDWARE_AVAILABLE = False


STATE_MESSAGES: Dict[str, tuple] = {
    "BOOTING":   ("TARS-X", "INITIALIZING..."),
    "ONLINE":    ("TARS-X", "SYSTEM ONLINE"),
    "LISTENING": ("TARS-X", "LISTENING..."),
    "THINKING":  ("TARS-X", "PROCESSING..."),
    "SPEAKING":  ("TARS-X", "SPEAKING..."),
    "WALKING":   ("TARS-X", "MOVEMENT ACTIVE"),
    "SLEEP":     ("TARS-X", "STANDBY MODE"),
    "ERROR":     ("TARS-X", "SYSTEM ERROR"),
}


class OLEDDisplay:
    def __init__(self, addr: int = 0x3C):
        self.oled = None
        self._frame = 0
        self.status = {
            "battery": 100,
            "wifi": False,
            "bt": False,
            "servo": "SIM",
            "mode": "ONLINE",
        }
        if HARDWARE_AVAILABLE:
            try:
                i2c = busio.I2C(board.SCL, board.SDA)
                self.oled = adafruit_ssd1306.SSD1306_I2C(128, 64, i2c, addr=addr)
                self.oled.fill(0)
                self.oled.show()
                logger.info("SSD1306 OLED initialized at 0x%02X", addr)
            except Exception as exc:
                logger.warning("OLED init failed (%s). Using console output.", exc)

    def update_telemetry(self, battery: int = None, wifi: bool = None, bt: bool = None, servo: str = None):
        if battery is not None:
            self.status["battery"] = battery
        if wifi is not None:
            self.status["wifi"] = wifi
        if bt is not None:
            self.status["bt"] = bt
        if servo is not None:
            self.status["servo"] = servo

    def show_state(self, state: str, detail: str = "") -> None:
        """Render a named TARS-X UI screen with top telemetry bar and expressive eyes."""
        self.status["mode"] = state
        title, subtitle = STATE_MESSAGES.get(state, ("TARS-X", state))
        if detail:
            subtitle = detail[:20]

        if self.oled is None:
            logger.info(
                "[OLED] %s | %s  [BAT:%d%% W:%d BT:%d SRV:%s]",
                title, subtitle,
                self.status["battery"], int(self.status["wifi"]),
                int(self.status["bt"]), self.status["servo"],
            )
            return

        image = Image.new("1", (128, 64))
        draw = ImageDraw.Draw(image)

        # Top telemetry bar (y: 0..12)
        w_txt = "W" if self.status["wifi"] else "-"
        b_txt = "B" if self.status["bt"] else "-"
        top_line = f"{w_txt} {b_txt} {self.status['servo'][:4]:<4} {self.status['battery']:3d}%"
        draw.text((2, 1), top_line, fill=255)
        draw.line((0, 13, 127, 13), fill=255)

        # Center status text
        draw.text((4, 18), title, fill=255)
        draw.text((4, 30), subtitle, fill=255)

        # Expressive minimalist TARS eye/visualizer bars (y: 46..60)
        self._frame = (self._frame + 1) % 4
        if state == "SPEAKING":
            heights = [4, 10, 6, 12][self._frame:] + [4, 10, 6, 12][:self._frame]
            for idx, h in enumerate(heights):
                x = 24 + idx * 22
                draw.rectangle((x, 60 - h, x + 14, 60), fill=255)
        elif state == "LISTENING":
            draw.ellipse((46, 46, 58, 58), outline=255, fill=255 if self._frame % 2 == 0 else 0)
            draw.ellipse((70, 46, 82, 58), outline=255, fill=255 if self._frame % 2 == 0 else 0)
        elif state == "ERROR":
            draw.line((48, 46, 58, 58), fill=255)
            draw.line((58, 46, 48, 58), fill=255)
            draw.line((70, 46, 80, 58), fill=255)
            draw.line((80, 46, 70, 58), fill=255)
        else:
            # Calm TARS segmented visor eyes
            draw.rectangle((42, 49, 58, 55), fill=255)
            draw.rectangle((70, 49, 86, 55), fill=255)

        self.oled.image(image)
        self.oled.show()
