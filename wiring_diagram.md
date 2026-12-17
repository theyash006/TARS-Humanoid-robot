# TARS-X Wiring & Electrical Diagram

## 1. Power Distribution (Dual-Rail Regulated)

```text
[2x 18650 Cells in Series (2S, 7.4V nom / 8.4V max)]
        |
   [2S 3A+ BMS Board]  <-- Balance tap (BM) connected between Cell 1 & Cell 2
        |
   [3A Blade/Glass Fuse]
        |
   [Main Power Rocker Switch]
        |
        +------------------------------+
        |                              |
  [Buck Converter #1]            [Buck Converter #2]
  Output: 5.10V (2.5A)           Output: 5.50V (3.0A)
        |                              |
        +--> Pi Zero 2 W (Pin 2/4 5V)  +--> PCA9685 V+ Terminal (Servos ONLY)
        +--> PAM8403 (5V VCC)
        |                              |
        +--------[ COMMON GND ]--------+---> Pi GND, PCA9685 GND, MPU6050 GND,
                                             OLED GND, PAM8403 GND, Button GND
```

> **CRITICAL:** Never connect servo power (`V+`) to the Raspberry Pi 5V pin. Always verify Buck #1 (5.1V) and Buck #2 (5.5V) with a multimeter **before** connecting the Pi or servos.

---

## 2. I2C Bus Pinout (Shared by MPU6050, OLED, PCA9685)

| Raspberry Pi Zero 2 W Pin | Function | Connects To |
|---|---|---|
| Pin 1 (3.3V) | Logic Power | MPU6050 `VCC`, SSD1306 `VCC`, PCA9685 `VCC` |
| Pin 3 (GPIO 2) | I2C `SDA` | MPU6050 `SDA`, SSD1306 `SDA`, PCA9685 `SDA` |
| Pin 5 (GPIO 3) | I2C `SCL` | MPU6050 `SCL`, SSD1306 `SCL`, PCA9685 `SCL` |
| Pin 6 / 9 / 14 | `GND` | Common Ground Bus |

### Expected `i2cdetect -y 1` Addresses
- `0x3C` — 0.96" SSD1306 OLED Display
- `0x40` — PCA9685 16-Channel PWM Servo Driver
- `0x68` — MPU6050 IMU (AD0 tied to GND)

---

## 3. Push Button (Wake & Emergency Stop)

| Component | Pi Zero 2 W Pin | Notes |
|---|---|---|
| Push Button Leg 1 | Pin 11 (`GPIO 17`) | Internal pull-up (`PUD_UP`) enabled in software |
| Push Button Leg 2 | Pin 9 (`GND`) | Short press = Voice Wake; Hold ≥1.5s = E-Stop |

---

## 4. Audio Output (Pi Zero 2 W -> RC Filter -> PAM8403 -> 8Ω Speaker)

The Pi Zero 2 W has no 3.5 mm audio jack. Enable PWM audio in `/boot/firmware/config.txt`:
```ini
dtoverlay=audremap,pins_18_19
```

Pass `GPIO 18` through a simple passive RC low-pass filter before feeding the PAM8403 input:
```text
GPIO 18 (PWM Audio) ---[ 270Ω ]---+---[ 10uF Cap (+) ]---> PAM8403 L_IN
                                  |
                              [ 33nF ]
                                  |
                                 GND --------------------> PAM8403 Audio GND
```
- Connect `PAM8403 L+ / L-` to the **8Ω speaker** terminals.
- **Do NOT** tie PAM8403 speaker outputs (`L-` or `R-`) to Ground — PAM8403 uses a bridged (BTL) Class-D output stage.
