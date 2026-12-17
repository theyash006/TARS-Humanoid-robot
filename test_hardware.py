"""Phase 2 bench diagnostic suite for OLED, MPU6050, Audio, and Wi-Fi."""

import time
from tars_x.config import load_config
from tars_x.display import OLEDDisplay
from tars_x.balance import BalanceSystem
from tars_x.audio import AudioOutput
from tars_x import wifi


def main():
    cfg = load_config()
    print("=== TARS-X Phase 2 Hardware Diagnostics ===")

    print(f"[1/4] Wi-Fi connected: {wifi.is_connected()} | Local IP: {wifi.get_local_ip()}")

    print("[2/4] Testing OLED states...")
    oled = OLEDDisplay(cfg["i2c"]["oled_addr"])
    for state in ("BOOTING", "ONLINE", "LISTENING", "SPEAKING"):
        oled.show_state(state)
        time.sleep(0.5)

    print("[3/4] Testing MPU6050 (5 samples)...")
    imu = BalanceSystem(cfg["balance"], i2c_bus=cfg["i2c"]["bus"], addr=cfg["i2c"]["mpu6050_addr"])
    imu.calibrate()
    for _ in range(5):
        pitch, roll, trim = imu.update()
        print(f"      Pitch={pitch:+6.2f} deg | Roll={roll:+6.2f} deg | PID_Trim={trim:+5.2f} deg")
        time.sleep(0.2)

    print("[4/4] Testing Audio (volume-capped)...")
    audio = AudioOutput(cfg["audio"])
    audio.speak("TARS X hardware diagnostics complete.")
    print("=== Diagnostics finished ===")


if __name__ == "__main__":
    main()
