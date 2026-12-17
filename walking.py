"""TARS-X walking, turning, standing, and folding gait controller."""

import logging
from typing import Optional

logger = logging.getLogger(__name__)


class WalkingController:
    def __init__(self, servos, walk_cfg: dict, balance=None):
        self.s = servos
        self.balance = balance
        self.step_delay = float(walk_cfg.get("step_delay_sec", 0.28))
        self.swing = float(walk_cfg.get("swing_angle_deg", 24.0))
        self.lift_drop = float(walk_cfg.get("lift_drop_deg", 72.0))
        self.lift_raise = float(walk_cfg.get("lift_raise_deg", 108.0))
        self.smooth_steps = int(walk_cfg.get("smooth_steps", 10))
        self.is_moving = False

    def _get_pitch_trim(self) -> float:
        if self.balance is None:
            return 0.0
        _, _, trim = self.balance.update()
        return trim

    def stand(self) -> None:
        self.is_moving = False
        logger.info("Action: STAND")
        self.s.center_all(duration_sec=0.35)

    def step_forward(self, cycles: int = 1) -> None:
        """TARS shuffle-lift forward gait."""
        self.is_moving = True
        logger.info("Action: FORWARD (%d cycle(s))", cycles)
        try:
            for _ in range(cycles):
                if self.s.estop_active:
                    break
                trim = self._get_pitch_trim()
                # 1. Drop inner legs to lift outer feet clear of floor
                self.s.move_smooth({"lift": self.lift_drop}, self.step_delay, self.smooth_steps)
                # 2. Swing outer legs forward
                self.s.move_smooth(
                    {"left_outer": 90 + self.swing + trim, "right_outer": 90 + self.swing + trim},
                    self.step_delay,
                    self.smooth_steps,
                )
                # 3. Transfer weight onto outer legs
                self.s.move_smooth({"lift": self.lift_raise}, self.step_delay, self.smooth_steps)
                # 4. Pull central torso forward to neutral
                self.s.move_smooth(
                    {"left_outer": 90 + trim, "right_outer": 90 + trim},
                    self.step_delay,
                    self.smooth_steps,
                )
        finally:
            self.is_moving = False

    def step_backward(self, cycles: int = 1) -> None:
        """TARS shuffle-lift backward gait."""
        self.is_moving = True
        logger.info("Action: BACKWARD (%d cycle(s))", cycles)
        try:
            for _ in range(cycles):
                if self.s.estop_active:
                    break
                trim = self._get_pitch_trim()
                self.s.move_smooth({"lift": self.lift_drop}, self.step_delay, self.smooth_steps)
                self.s.move_smooth(
                    {"left_outer": 90 - self.swing + trim, "right_outer": 90 - self.swing + trim},
                    self.step_delay,
                    self.smooth_steps,
                )
                self.s.move_smooth({"lift": self.lift_raise}, self.step_delay, self.smooth_steps)
                self.s.move_smooth(
                    {"left_outer": 90 + trim, "right_outer": 90 + trim},
                    self.step_delay,
                    self.smooth_steps,
                )
        finally:
            self.is_moving = False

    def turn_left(self, cycles: int = 1) -> None:
        """Differential yaw turn left."""
        self.is_moving = True
        logger.info("Action: TURN LEFT (%d cycle(s))", cycles)
        try:
            for _ in range(cycles):
                if self.s.estop_active:
                    break
                self.s.move_smooth({"lift": self.lift_drop}, self.step_delay, self.smooth_steps)
                self.s.move_smooth(
                    {"left_outer": 90 - self.swing, "right_outer": 90 + self.swing},
                    self.step_delay,
                    self.smooth_steps,
                )
                self.s.move_smooth({"lift": self.lift_raise}, self.step_delay, self.smooth_steps)
                self.s.center_all(duration_sec=self.step_delay)
        finally:
            self.is_moving = False

    def turn_right(self, cycles: int = 1) -> None:
        """Differential yaw turn right."""
        self.is_moving = True
        logger.info("Action: TURN RIGHT (%d cycle(s))", cycles)
        try:
            for _ in range(cycles):
                if self.s.estop_active:
                    break
                self.s.move_smooth({"lift": self.lift_drop}, self.step_delay, self.smooth_steps)
                self.s.move_smooth(
                    {"left_outer": 90 + self.swing, "right_outer": 90 - self.swing},
                    self.step_delay,
                    self.smooth_steps,
                )
                self.s.move_smooth({"lift": self.lift_raise}, self.step_delay, self.smooth_steps)
                self.s.center_all(duration_sec=self.step_delay)
        finally:
            self.is_moving = False

    def fold(self) -> None:
        """Compact folded stance."""
        logger.info("Action: FOLD")
        self.s.move_smooth(
            {
                "lift": self.lift_raise,
                "left_outer": 125,
                "right_outer": 125,
                "left_inner": 65,
                "right_inner": 65,
            },
            duration_sec=0.5,
            steps=15,
        )

    def unfold(self) -> None:
        """Return to upright standing posture."""
        logger.info("Action: UNFOLD")
        self.stand()
