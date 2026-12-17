"""MPU6050 IMU driver with calibration, complementary filter, and PID tilt controller."""

import logging
import math
import time
from typing import Tuple

logger = logging.getLogger(__name__)

try:
    from smbus2 import SMBus
    HARDWARE_AVAILABLE = True
except Exception:
    HARDWARE_AVAILABLE = False


class PIDController:
    """Simple bounded PID controller for subtle balance trim compensation."""

    def __init__(self, kp: float, ki: float, kd: float, output_limit: float = 8.0):
        self.kp = kp
        self.ki = ki
        self.kd = kd
        self.limit = abs(output_limit)
        self._integral = 0.0
        self._prev_error = 0.0

    def reset(self) -> None:
        self._integral = 0.0
        self._prev_error = 0.0

    def compute(self, setpoint: float, measured: float, dt: float) -> float:
        error = setpoint - measured
        dt = max(dt, 1e-3)
        self._integral += error * dt
        # Anti-windup clamp
        max_i = self.limit / max(self.ki, 1e-6)
        self._integral = max(-max_i, min(max_i, self._integral))
        derivative = (error - self._prev_error) / dt
        self._prev_error = error
        output = self.kp * error + self.ki * self._integral + self.kd * derivative
        return max(-self.limit, min(self.limit, output))


class BalanceSystem:
    def __init__(self, balance_cfg: dict, i2c_bus: int = 1, addr: int = 0x68):
        self.addr = addr
        self.alpha = float(balance_cfg.get("complementary_alpha", 0.96))
        self.cal_samples = int(balance_cfg.get("calibration_samples", 100))

        pid_cfg = balance_cfg.get("pid", {})
        self.pitch_pid = PIDController(
            kp=float(pid_cfg.get("kp", 0.45)),
            ki=float(pid_cfg.get("ki", 0.02)),
            kd=float(pid_cfg.get("kd", 0.08)),
            output_limit=float(pid_cfg.get("output_limit_deg", 8.0)),
        )

        self.pitch = 0.0
        self.roll = 0.0
        self.gx_bias = 0.0
        self.gy_bias = 0.0
        self.pitch_offset = 0.0
        self.roll_offset = 0.0
        self.last_time = time.monotonic()
        self.bus = None

        if HARDWARE_AVAILABLE:
            try:
                self.bus = SMBus(i2c_bus)
                self.bus.write_byte_data(self.addr, 0x6B, 0x00)  # Wake MPU6050
                time.sleep(0.05)
                logger.info("MPU6050 initialized at 0x%02X", self.addr)
            except Exception as exc:
                logger.warning("MPU6050 init failed (%s). Running in simulation mode.", exc)
                self.bus = None

    def _read_word_2c(self, reg: int) -> int:
        high = self.bus.read_byte_data(self.addr, reg)
        low = self.bus.read_byte_data(self.addr, reg + 1)
        val = (high << 8) | low
        return val - 65536 if val >= 0x8000 else val

    def _read_raw_scaled(self) -> Tuple[float, float, float, float, float]:
        ax = self._read_word_2c(0x3B) / 16384.0
        ay = self._read_word_2c(0x3D) / 16384.0
        az = self._read_word_2c(0x3F) / 16384.0
        gx = self._read_word_2c(0x43) / 131.0
        gy = self._read_word_2c(0x45) / 131.0
        return ax, ay, az, gx, gy

    def calibrate(self) -> None:
        """Measure stationary bias for gyroscope and neutral standing angle."""
        if self.bus is None:
            logger.info("[SIM] IMU calibration skipped (no hardware).")
            return
        logger.info("Calibrating MPU6050 (%d samples)... Keep TARS-X upright and still.", self.cal_samples)
        gx_sum = gy_sum = pitch_sum = roll_sum = 0.0
        for _ in range(self.cal_samples):
            ax, ay, az, gx, gy = self._read_raw_scaled()
            gx_sum += gx
            gy_sum += gy
            pitch_sum += math.degrees(math.atan2(ay, math.sqrt(ax * ax + az * az)))
            roll_sum += math.degrees(math.atan2(-ax, az))
            time.sleep(0.005)

        self.gx_bias = gx_sum / self.cal_samples
        self.gy_bias = gy_sum / self.cal_samples
        self.pitch_offset = pitch_sum / self.cal_samples
        self.roll_offset = roll_sum / self.cal_samples
        self.pitch = 0.0
        self.roll = 0.0
        self.last_time = time.monotonic()
        logger.info(
            "Calibration complete. Offset pitch=%.2f deg, roll=%.2f deg",
            self.pitch_offset,
            self.roll_offset,
        )

    def update(self) -> Tuple[float, float, float]:
        """Update complementary filter and return (pitch_deg, roll_deg, pid_trim_deg)."""
        now = time.monotonic()
        dt = max(now - self.last_time, 1e-3)
        self.last_time = now

        if self.bus is None:
            return self.pitch, self.roll, 0.0

        ax, ay, az, gx, gy = self._read_raw_scaled()
        gx -= self.gx_bias
        gy -= self.gy_bias

        accel_pitch = math.degrees(math.atan2(ay, math.sqrt(ax * ax + az * az))) - self.pitch_offset
        accel_roll = math.degrees(math.atan2(-ax, az)) - self.roll_offset

        self.pitch = self.alpha * (self.pitch + gx * dt) + (1.0 - self.alpha) * accel_pitch
        self.roll = self.alpha * (self.roll + gy * dt) + (1.0 - self.alpha) * accel_roll

        pid_trim = self.pitch_pid.compute(0.0, self.pitch, dt)
        return self.pitch, self.roll, pid_trim

    def is_tilt_unsafe(self, max_tilt_deg: float) -> bool:
        return abs(self.pitch) > max_tilt_deg or abs(self.roll) > max_tilt_deg
