"""Safe PCA9685 servo controller with angle clamping, smooth interpolation, and E-stop."""

import logging
import time
from typing import Dict

logger = logging.getLogger(__name__)

try:
    import board
    import busio
    from adafruit_pca9685 import PCA9685
    from adafruit_motor import servo as adafruit_servo
    HARDWARE_AVAILABLE = True
except Exception:
    HARDWARE_AVAILABLE = False


class ServoController:
    def __init__(self, servo_cfg: Dict[str, dict], i2c_addr: int = 0x40, freq_hz: int = 50):
        self.cfg = servo_cfg
        self.servos = {}
        self.current_angles: Dict[str, float] = {}
        self.pca = None
        self.estop_active = False

        for name, params in servo_cfg.items():
            self.current_angles[name] = float(params["neutral"])

        if HARDWARE_AVAILABLE:
            try:
                i2c = busio.I2C(board.SCL, board.SDA)
                self.pca = PCA9685(i2c, address=i2c_addr)
                self.pca.frequency = freq_hz
                for name, params in servo_cfg.items():
                    self.servos[name] = adafruit_servo.Servo(
                        self.pca.channels[params["channel"]],
                        min_pulse=500,
                        max_pulse=2500,
                    )
                logger.info("PCA9685 initialized at 0x%02X (%d Hz)", i2c_addr, freq_hz)
            except Exception as exc:
                logger.warning("PCA9685 init failed (%s). Running in simulation mode.", exc)
                self.pca = None
        else:
            logger.info("Servo hardware libraries unavailable; running in simulation mode.")

    def _apply_limits(self, name: str, angle: float) -> float:
        params = self.cfg[name]
        trimmed = angle + float(params.get("trim", 0.0))
        clamped = max(float(params["min"]), min(float(params["max"]), trimmed))
        return 180.0 - clamped if params.get("invert", False) else clamped

    def set_angle(self, name: str, angle: float) -> None:
        """Immediately command a single servo with safety clamping."""
        if self.estop_active:
            return
        if name not in self.cfg:
            raise KeyError(f"Unknown servo: {name}")

        hw_angle = self._apply_limits(name, angle)
        self.current_angles[name] = angle
        if name in self.servos:
            self.servos[name].angle = hw_angle
        else:
            logger.debug("[SIM] Servo %-11s -> %.1f deg (hw=%.1f)", name, angle, hw_angle)

    def move_smooth(self, targets: Dict[str, float], duration_sec: float = 0.3, steps: int = 10) -> None:
        """Linearly interpolate multiple servos simultaneously to reduce mechanical shock."""
        if self.estop_active:
            return
        steps = max(1, int(steps))
        starts = {name: self.current_angles[name] for name in targets}
        dt = duration_sec / steps

        for step in range(1, steps + 1):
            if self.estop_active:
                return
            frac = step / steps
            for name, target in targets.items():
                interp = starts[name] + (target - starts[name]) * frac
                self.set_angle(name, interp)
            time.sleep(dt)

    def center_all(self, duration_sec: float = 0.35) -> None:
        """Move all servos smoothly to their configured neutral angles."""
        targets = {name: float(p["neutral"]) for name, p in self.cfg.items()}
        self.move_smooth(targets, duration_sec=duration_sec, steps=10)

    def reset_estop(self) -> None:
        self.estop_active = False

    def emergency_stop(self) -> None:
        """Cut PWM duty cycle on all channels immediately."""
        self.estop_active = True
        if self.pca is not None:
            for ch in range(16):
                self.pca.channels[ch].duty_cycle = 0
        logger.warning("[SAFETY] Emergency stop engaged: all servo PWM channels cut.")

    def status_label(self) -> str:
        if self.estop_active:
            return "ESTOP"
        return "HW" if self.pca is not None else "SIM"
