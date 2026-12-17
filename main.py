"""TARS-X main state-machine orchestrator and safety monitor."""

import logging
import queue
import signal
import sys
import time

from tars_x.config import load_config
from tars_x.servo_control import ServoController
from tars_x.balance import BalanceSystem
from tars_x.walking import WalkingController
from tars_x.display import OLEDDisplay
from tars_x.button import PushButton
from tars_x.voice import VoiceAssistant
from tars_x.bluetooth import BluetoothServer
from tars_x.battery import BatteryMonitor
from tars_x import wifi

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("tars_x.main")


class TarsXRobot:
    def __init__(self):
        self.cfg = load_config()
        self.cmd_queue: "queue.Queue[str]" = queue.Queue()
        self.running = True
        self.sleeping = False

        i2c = self.cfg["i2c"]
        self.display = OLEDDisplay(addr=i2c["oled_addr"])
        self.display.show_state("BOOTING")

        self.battery = BatteryMonitor(self.cfg["battery"])
        self.servos = ServoController(
            self.cfg["servos"], i2c_addr=i2c["pca9685_addr"], freq_hz=i2c["pwm_freq_hz"]
        )
        self.balance = BalanceSystem(
            self.cfg["balance"], i2c_bus=i2c["bus"], addr=i2c["mpu6050_addr"]
        )
        self.walker = WalkingController(self.servos, self.cfg["walking"], balance=self.balance)
        self.voice = VoiceAssistant(self.display, self.walker, self.cfg["audio"], self.cfg["ai"])

        gpio_cfg = self.cfg["gpio"]
        self.button = PushButton(
            pin=gpio_cfg["button_pin"],
            on_short_press=lambda: self.cmd_queue.put("VOICE MODE"),
            on_long_press=self.trigger_estop,
            long_press_sec=float(gpio_cfg.get("long_press_sec", 1.5)),
        )

        bt_cfg = self.cfg["bluetooth"]
        self.bt = BluetoothServer(
            on_command=self.cmd_queue.put,
            channel=int(bt_cfg.get("rfcomm_channel", 1)),
        )
        if bt_cfg.get("enabled", True):
            self.bt.start()

    def trigger_estop(self, reason: str = "E-STOP ACTIVE") -> None:
        logger.warning("Triggering Emergency Stop: %s", reason)
        self.servos.emergency_stop()
        self.display.update_telemetry(servo=self.servos.status_label())
        self.display.show_state("ERROR", reason)

    def handle_command(self, cmd: str) -> None:
        logger.info("Executing command: %s", cmd)
        if cmd == "WAKE UP":
            self.sleeping = False
            self.servos.reset_estop()
            self.walker.stand()
            self.display.show_state("ONLINE")
            return
        if cmd == "SLEEP":
            self.sleeping = True
            self.walker.fold()
            self.display.show_state("SLEEP")
            return
        if self.sleeping or self.servos.estop_active:
            return

        if cmd == "FORWARD":
            self.display.show_state("WALKING", "FORWARD")
            self.walker.step_forward(1)
            self.display.show_state("ONLINE")
        elif cmd == "BACKWARD":
            self.display.show_state("WALKING", "BACKWARD")
            self.walker.step_backward(1)
            self.display.show_state("ONLINE")
        elif cmd == "LEFT":
            self.display.show_state("WALKING", "TURN LEFT")
            self.walker.turn_left(1)
            self.display.show_state("ONLINE")
        elif cmd == "RIGHT":
            self.display.show_state("WALKING", "TURN RIGHT")
            self.walker.turn_right(1)
            self.display.show_state("ONLINE")
        elif cmd == "FOLD":
            self.walker.fold()
        elif cmd == "UNFOLD":
            self.walker.unfold()
        elif cmd == "STOP":
            self.walker.stand()
            self.display.show_state("ONLINE")
        elif cmd == "VOICE MODE":
            self.voice.listen_and_respond()

    def run(self) -> None:
        self.balance.calibrate()
        self.walker.stand()
        self.display.update_telemetry(
            battery=self.battery.get_percentage(),
            wifi=wifi.is_connected(),
            bt=self.bt.connected,
            servo=self.servos.status_label(),
        )
        self.display.show_state("ONLINE")

        loop_dt = 1.0 / float(self.cfg["robot"].get("loop_hz", 20))
        max_tilt = float(self.cfg["robot"].get("emergency_tilt_deg", 25.0))
        last_telemetry = time.monotonic()

        while self.running:
            self.balance.update()
            if not self.servos.estop_active and self.balance.is_tilt_unsafe(max_tilt):
                self.trigger_estop("TILT LIMIT!")

            try:
                cmd = self.cmd_queue.get_nowait()
                self.handle_command(cmd)
            except queue.Empty:
                pass

            if time.monotonic() - last_telemetry >= 5.0:
                last_telemetry = time.monotonic()
                self.display.update_telemetry(
                    battery=self.battery.get_percentage(),
                    wifi=wifi.is_connected(),
                    bt=self.bt.connected,
                    servo=self.servos.status_label(),
                )
                if not self.servos.estop_active and not self.sleeping:
                    self.display.show_state("ONLINE")

            time.sleep(loop_dt)

    def shutdown(self) -> None:
        logger.info("Shutting down TARS-X safely...")
        self.running = False
        self.bt.stop()
        self.servos.emergency_stop()
        self.button.cleanup()
        self.display.show_state("SLEEP", "POWER OFF")


def main() -> None:
    robot = TarsXRobot()

    def _sig_handler(signum, _frame):
        logger.info("Received signal %d", signum)
        robot.running = False

    signal.signal(signal.SIGINT, _sig_handler)
    signal.signal(signal.SIGTERM, _sig_handler)

    try:
        robot.run()
    finally:
        robot.shutdown()


if __name__ == "__main__":
    main()
