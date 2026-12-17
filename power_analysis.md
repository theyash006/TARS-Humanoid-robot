# TARS-X Power Architecture & Electrical Compatibility

## 1. Battery Pack Specification
- **Configuration:** 2S1P 18650 Li-ion (2 cells in series)
- **Nominal Voltage:** 7.4V | **Full Charge:** 8.4V | **Safe Cutoff:** 6.0V (3.0V/cell)
- **Capacity:** 2500 mAh (~18.5 Wh nominal, ~15.5 Wh usable after ~85% buck conversion efficiency)
- **Protection:** 2S 8.4V BMS (≥3A continuous) + inline **3A fast-blow fuse** + main SPST rocker switch.
- **Charging:** Dedicated 8.4V 1A Li-ion CC/CV charger connected through the 2S BMS charging port. Never charge without balance protection.

## 2. Current & Power Budget

| Subsystem | Rail Voltage | Typical Current | Peak Current | Avg Power |
|---|---:|---:|---:|---:|
| Raspberry Pi Zero 2 W (Wi-Fi + BT) | 5.1V | 280 mA | 550 mA | 1.43 W |
| OLED SSD1306 + MPU6050 + PCA9685 Logic | 3.3V | 45 mA | 60 mA | 0.15 W |
| PAM8403 + 8Ω Speaker (capped ≤35% vol) | 5.1V | 80 mA | 180 mA | 0.41 W |
| 5× MG90S Servos (Walking, 2–3 active) | 5.5V | 650 mA | 2,100 mA | 3.58 W |
| **Total (Stationary Voice Mode)** | — | **~405 mA** | **~790 mA** | **~2.0 W** |
| **Total (Active Walking + Voice)** | — | **~1.05 A** | **~2.89 A** | **~5.6 W** |

### Estimated Runtime (2S 2500 mAh)
- **Stationary AI Assistant Mode:** ~15.5 Wh / 2.2 W ≈ **6–7 hours**
- **Mixed Walking + Voice Mode:** ~15.5 Wh / 5.6 W ≈ **2.0–2.5 hours**

## 3. PAM8403 + 8Ω 0.5W Speaker Compatibility Check
- At 5.0V supply, a PAM8403 channel can deliver up to **~1.8W RMS into 8Ω**, which exceeds a **0.5W** speaker's thermal limit by **3.6×**.
- **Mitigation:** `tars_x/audio.py` enforces an ALSA volume cap (`max_volume_percent: 35`). For louder outdoor speech, upgrade to an **8Ω 3W** speaker (~₹60).
