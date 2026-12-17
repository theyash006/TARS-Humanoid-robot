# TARS-X Development Roadmap (7 Phases)

Do **not** advance to the next phase until every checkbox in the current phase is verified.

- [ ] **Phase 1: Mechanical Design**
  - Finalize outer panel height/depth (preserving 17 mm width)
  - Print test hinge & MG90S central bracket in PETG
  - Verify total projected mass stays under 900 g
- [ ] **Phase 2: Electronics Bench Test**
  - Verify Buck #1 = 5.10V and Buck #2 = 5.50V with multimeter
  - Confirm `i2cdetect -y 1` sees `0x3C`, `0x40`, `0x68`
  - Run `python3 scripts/test_hardware.py` (OLED, MPU6050, button, speaker)
- [ ] **Phase 3: Movement & Gait**
  - Run `python3 scripts/calibrate_servos.py` before attaching horns
  - Validate stand, forward, backward, left turn, right turn, fold/unfold
- [ ] **Phase 4: Balance & Safety**
  - Verify MPU6050 pitch/roll stability with complementary filter
  - Tune PID gains in `config/settings.yaml`
  - Confirm automatic E-stop triggers cleanly past ±25° tilt
- [ ] **Phase 5: Voice & Cloud AI**
  - Test USB mic (or BT TWS HFP) recording quality
  - Verify Gemini API response latency and conversational memory
  - Test voice-triggered walking commands
- [ ] **Phase 6: Mechanical & Wiring Integration**
  - Route harnesses through internal cable channels
  - Mount OLED in Panel 3, speaker in acoustic cavity, batteries at lowest CoG
  - Install `scripts/tars-x.service`
- [ ] **Phase 7: Full System Validation**
  - Endurance walk test, thermal check on MG90S servos, battery runtime log
  - Android Bluetooth app control test & emergency stop verification
