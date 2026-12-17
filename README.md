# TARS-X — AI-Powered Autonomous Walking Robot

![Platform](https://img.shields.io/badge/Platform-Raspberry%20Pi%20Zero%202%20W-C51A4A?style=flat-square)
![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=flat-square)
![Status](https://img.shields.io/badge/Status-Engineering%20%26%20Firmware%20Ready-2EA44F?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-blue?style=flat-square)

**TARS-X** is a compact, segmented, rectangular walking robot inspired by TARS from *Interstellar*. Built around a **Raspberry Pi Zero 2 W**, it combines a custom central-torso **5-servo walking mechanism** (preserving the sleek **17 mm** outer leg profile), **MPU6050 IMU tilt monitoring & PID trim**, a **0.96" SSD1306 OLED UI**, **cloud-powered voice AI**, **Bluetooth smartphone control**, and a **dual-rail regulated 2S 18650 power system**.

---

## System Architecture

```text
+-------------------------------------------------------------------+
|                        TARS-X ARCHITECTURE                        |
+-------------------------------------------------------------------+
|  [Cloud AI API] <--- Wi-Fi (802.11n) ---> [Raspberry Pi Zero 2 W] |
|  [Android App]  <--- BT 5.0 (RFCOMM) ---> [ 512MB RAM, Quad A53 ] |
|                                               |     |       |     |
|                 +-----------------------------+     |       |     |
|                 |                                   |       |     |
|          [I2C Bus (GPIO 2/3)]               [GPIO 17]   [Audio]   |
|         /        |          \                   |       (PWM/USB) |
|  [MPU6050]  [SSD1306 OLED]  [PCA9685]     [Push Button]     |     |
|   (0x68)       (0x3C)        (0x40)      (Wake / E-Stop) [PAM8403]|
|                                |                             |    |
|                          [5x MG90S Servos]            [8Ω Speaker]|
+-------------------------------------------------------------------+
|  DUAL-RAIL POWER SUBSYSTEM                                        |
|  [2x 18650 Li-ion (2S 7.4V)] -> [2S BMS + 3A Fuse + Main Switch]  |
|         |                                     |                   |
|   [Buck #1: 5.1V 2.5A]                  [Buck #2: 5.5V 3.0A]      |
|   Pi Zero 2 W, OLED, MPU6050, PAM8403   All MG90S Servos ONLY     |
|         +------------- Common Ground -------------+               |
+-------------------------------------------------------------------+
```

---

## Key Features
- **TARS Walking Gait:** Forward, backward, differential left/right turning, standing, and body folding/unfolding using 5× MG90S servos mounted inside the central torso core (preserving 17 mm outer leg width).
- **IMU Balance & Safety:** MPU6050 6-axis sensor with startup bias calibration, complementary filter (pitch/roll), PID trim correction, and automatic **±25° tilt Emergency Stop**.
- **0.96" OLED Interface:** Live status bar (battery %, Wi-Fi, Bluetooth, servo state), animated TARS eyes/bars, and dedicated states (`BOOTING`, `ONLINE`, `LISTENING`, `THINKING`, `SPEAKING`, `WALKING`, `ERROR`).
- **Cloud Voice Assistant:** Lightweight REST integration for Gemini API with conversational memory, movement voice commands, and volume-capped PAM8403 TTS output.
- **Bluetooth Remote Control:** Ready for an Android controller app (`FORWARD`, `BACKWARD`, `LEFT`, `RIGHT`, `STOP`, `FOLD`, `UNFOLD`, `VOICE MODE`, `SLEEP`, `WAKE UP`).
- **Simulation Fallback:** Every hardware module degrades gracefully when run on a laptop (Windows/Linux) for dry-run testing before deploying to the Pi.

---

## Hardware Bill of Materials (Approx. India Pricing)

| Component | Qty | Role | Approx. INR |
|---|---:|---|---:|
| Raspberry Pi Zero 2 W | 1 | Main controller (Wi-Fi + BT 5.0) | ₹1,650 – ₹2,000 |
| MG90S Metal-Gear Micro Servo | 5 | Outer pitch (×2), inner pitch (×2), lift (×1) | ₹650 – ₹800 |
| PCA9685 16-Ch I2C PWM Driver | 1 | Jitter-free hardware PWM for servos | ₹180 – ₹250 |
| MPU6050 6-Axis IMU | 1 | Pitch/roll sensing & E-stop | ₹120 – ₹180 |
| 0.96" SSD1306 I2C OLED | 1 | Status display & animations (Panel 3) | ₹180 – ₹240 |
| PAM8403 Stereo Amp Module | 1 | Audio amplification | ₹40 – ₹60 |
| 8Ω 0.5W (or 8Ω 3W) Speaker | 1 | Voice output (capped at ≤35% for 0.5W) | ₹50 – ₹90 |
| 18650 Li-ion Cells (2500 mAh) | 2 | 2S 7.4V main battery pack | ₹300 – ₹450 |
| 2S 8.4V BMS Board (3A+) | 1 | Overcharge/overdischarge/short protection | ₹60 – ₹100 |
| Buck Converter (LM2596 / Mini360) | 2 | Isolated 5.1V logic & 5.5V servo rails | ₹120 – ₹180 |
| Push Button, Rocker Switch, 3A Fuse | 1 set | Control, main power, circuit protection | ₹80 – ₹120 |
| Mini USB Microphone *(Recommended)* | 1 | Reliable STT (fallback for BT TWS HFP) | ₹150 – ₹250 |
| **Estimated Total** | — | *(Excluding 3D-printer filament)* | **~₹3,580 – ₹4,720** |

---

## Repository Structure

```text
TARS-X/
├── README.md
├── LICENSE
├── requirements.txt
├── .env.example
├── .gitignore
├── config/
│   └── settings.yaml            # Pins, I2C addresses, servo limits, PID gains
├── docs/
│   ├── wiring_diagram.md        # Pin-to-pin wiring & audio RC filter schematic
│   ├── mechanical_design.md     # 17mm leg solution, torque math & 3D print specs
│   ├── power_analysis.md        # Current budget, runtime & battery safety
│   └── development_roadmap.md   # 7-phase build & validation checklist
├── scripts/
│   ├── install.sh               # Raspberry Pi OS dependency setup
│   ├── calibrate_servos.py      # Interactive servo centering & trim utility
│   ├── test_hardware.py         # Phase 2 diagnostic suite
│   └── tars-x.service           # systemd auto-start service
└── tars_x/
    ├── __init__.py
    ├── main.py                  # Main state machine & safety loop
    ├── config.py                # YAML + .env configuration loader
    ├── servo_control.py         # PCA9685 driver, smooth moves & E-stop
    ├── walking.py               # Forward, backward, turn, fold & unfold gaits
    ├── balance.py               # MPU6050 calibration, complementary filter & PID
    ├── display.py               # SSD1306 UI screens, status bar & eyes
    ├── voice.py                 # Voice assistant pipeline orchestrator
    ├── speech_recognition.py    # Audio capture & STT engine
    ├── ai_brain.py              # Cloud Gemini API client with memory
    ├── audio.py                 # Volume-capped TTS & PAM8403 output
    ├── bluetooth.py             # RFCOMM command listener for Android app
    ├── wifi.py                  # Wi-Fi connectivity & IP monitor
    ├── battery.py               # 2S Li-ion discharge curve estimator
    └── button.py                # Short-press wake & long-press E-stop handler
```

---

## Installation & Quick Start

### 1. Clone and Run Setup (Raspberry Pi OS)
```bash
git clone https://github.com/theyash006/TARS-X.git
cd TARS-X
chmod +x scripts/install.sh
./scripts/install.sh
```

### 2. Configure API Key
```bash
cp .env.example .env
nano .env   # Add your GEMINI_API_KEY
```

### 3. Validate Hardware & Calibrate Servos (Before Attaching Horns!)
```bash
source venv/bin/activate
python3 scripts/test_hardware.py
python3 scripts/calibrate_servos.py
```

### 4. Run TARS-X
```bash
python3 -m tars_x.main
```

### 5. Optional: Auto-Start on Boot
```bash
sudo cp scripts/tars-x.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable tars-x.service
sudo systemctl start tars-x.service
```

---

## Critical Safety Rules
1. **Never** power MG90S servos from the Raspberry Pi 5V pin or GPIO pins.
2. Always keep a **common ground (GND)** between Buck #1 (logic) and Buck #2 (servos).
3. Keep `audio.max_volume_percent` at **≤ 35%** if using an **8Ω 0.5W** speaker with the PAM8403 amplifier.
4. Always run `scripts/calibrate_servos.py` **before** screwing servo horns onto the linkages.
5. **Emergency Stop:** Hold the physical push button (GPIO 17) for 1.5 seconds, press `Ctrl+C`, or tilt the robot beyond ±25° to cut PWM signals immediately.
