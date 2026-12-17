# TARS-X Mechanical Design & 3D Printing Specification

## 1. Solving the 17 mm Outer Leg Constraint
An MG90S servo body measures **22.8 × 12.2 × 28.5 mm** (excluding mounting ears), so it cannot fit inside a **17 mm** wide outer leg without bulging the exterior silhouette.

### Central Torso Drive Architecture
- **Outer Panels (Legs 1 & 4):** Kept completely hollow/structural at **17 mm width**. No motors inside.
- **Central Torso Core (Panels 2 & 3):** Joined internally to create a **~34–38 mm** thick chassis cavity while keeping the external vertical split-seam cosmetic line.
- **5× MG90S Placement:**
  1. `left_outer` (Ch 0) & `right_outer` (Ch 1): Mounted vertically inside the upper central core, shafts coaxial with the outer hip axis, driving 3D-printed flange couplers bolted to the inside faces of Legs 1 & 4.
  2. `left_inner` (Ch 2) & `right_inner` (Ch 3): Mounted lower in the central core to pitch/stabilize inner legs and perform body folding/unfolding.
  3. `lift` (Ch 4): Central double-crank bellcrank actuator using **2 mm steel piano wire / M2 ball links** to raise and lower the inner torso by **12–15 mm** relative to the outer legs.

---

## 2. Walking Gait Sequence (Shuffle-Lift)

```text
Phase 1: Neutral    Phase 2: Drop Inner  Phase 3: Swing Outer  Phase 4: Plant & Pull
 [O][I][I][O]         [O]      [O]         [O]        [O]        [O][I][I][O]
 |  ||  ||  |         |  [I][I]  |          \  [I][I]  /         |  ||  ||  |
 |__||__||__|         |__||__||__|           \__||__||/          |__||__||__|
                      (Lift drops)       (Outer swings fwd)    (Torso pulls fwd)
```

- **Left / Right Turn:** Differential outer-leg sweep (left outer swings backward while right outer swings forward, or vice versa) while inner legs support the weight.

---

## 3. Weight Budget & Torque Verification

| Subsystem | Estimated Mass (g) |
|---|---:|
| 3D-Printed Panels & Internal Frame | 380 g |
| 5× MG90S Servos + Linkages | 85 g |
| 2× 18650 Cells + Holder + BMS | 120 g |
| Pi Zero 2 W + PCA9685 + MPU6050 + OLED + PAM8403 | 75 g |
| Speaker + Buck Converters + Wires + M2.5/M3 Screws | 140 g |
| **Target Total Mass** | **~800 g (Max limit: 900 g)** |

### MG90S Static Torque Check (at 5.5V)
- **MG90S Stall Torque @ 5.5V:** ~2.0 kg·cm
- **Safe Continuous Working Torque (50% derating):** ~1.0 kg·cm
- **Lift-Axis Requirement:** With total mass $m = 0.85	ext{ kg}$ and crank lever arm $r = 1.0	ext{ cm}$:
  $$\tau = m \times r = 0.85\text{ kg} \times 1.0\text{ cm} = 0.85\text{ kg}\cdot\text{cm} \le 1.0\text{ kg}\cdot\text{cm}$$
- **Engineering Rule:** Keep the lift crank radius **≤ 10–12 mm** and total robot mass **< 900 g**. Place the 2× 18650 batteries in the **lowest third** of Panels 2 & 3 to keep the Center of Gravity (CoG) below the hip pivot axis.

---

## 4. 3D Printing Recommendations
- **Structural Frame, Servo Brackets, Hinges, Bellcranks:** **PETG**, 0.2 mm layer height, **4 walls (1.6 mm)**, **35% gyroid infill**.
- **Outer Cosmetic Panels & Access Covers:** **PLA+**, 0.2 mm layer height, **2–3 walls**, **15% infill** (saves weight).
- **Clearances:** Design sliding/hinge radial clearances at **0.35 mm**; press-fit bearing/shaft holes at **+0.15 mm**.
- **Fasteners:** Use **M2.5 / M3 brass heat-set inserts** for removable back access panels so electronics remain serviceable.
