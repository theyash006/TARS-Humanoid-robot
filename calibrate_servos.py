"""Interactive servo centering & trim calibration tool (Phase 3)."""

from tars_x.config import load_config
from tars_x.servo_control import ServoController


def main():
    cfg = load_config()
    servos = ServoController(cfg["servos"], i2c_addr=cfg["i2c"]["pca9685_addr"])
    print("=== TARS-X Servo Calibration Utility ===")
    print("WARNING: Disconnect linkage horns before centering!")
    servos.center_all()
    print("All servos commanded to neutral (90 deg). Attach horns straight now.")

    try:
        while True:
            raw = input("Enter '<servo_name> <angle>' (or 'center' / 'quit'): ").strip()
            if raw.lower() in ("q", "quit", "exit"):
                break
            if raw.lower() == "center":
                servos.center_all()
                continue
            parts = raw.split()
            if len(parts) != 2:
                print(f"Available servos: {list(cfg['servos'].keys())}")
                continue
            name, angle_str = parts
            if name not in cfg["servos"]:
                print(f"Unknown servo '{name}'. Choose from {list(cfg['servos'].keys())}")
                continue
            servos.set_angle(name, float(angle_str))
    finally:
        servos.emergency_stop()


if __name__ == "__main__":
    main()
