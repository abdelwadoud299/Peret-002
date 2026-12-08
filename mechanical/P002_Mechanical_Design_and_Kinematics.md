# PERET-002 (`P002`) — Finalized 6WD Rocker-Bogie Mechanical Design

**Phase:** `G4` — Mechanical Design (Locked & Verified in FreeCAD 26.3)  
**Fabrication Baseline:** `3 mm` Cairo standard MDF/Plywood box + `3 mm` Smoked Acrylic lid + `PETG` / `PLA+` 3D-printed suspension & mounts (`M3` + `M8` `608ZZ` pivots).

---

## 1. Locked Envelope & Kinematics
- **Enclosed Box (`5-Panel Tab-and-Slot`):** `280 mm` (L) × `190 mm` (W) × `74 mm` (H), **`105 mm` belly ground clearance**.
- **Wheelbase & Track:** `300 mm` axle-to-axle (`±150 mm`) × `340 mm` track (`±170 mm`), `6× Ø85 mm × 32 mm` off-the-shelf RC rubber wheels.
- **Suspension:** Articulated 6WD Rocker-Bogie with `608ZZ` bearings (`M8 × 45 mm` hex bolts + Nyloc locknuts) and top `Differential_Bar` on a bolted `Diff_Center_Tower` + `Tie_Rod_L/R` (`M3 × 16 mm`).
- **Front Payload & Sensors:** `-25°` `USB_Webcam` mast (`z = 223 mm`), `2× SG90` Pan-Tilt nose gimbal (`z = 122..165 mm`), `4× VL53L0X` corner brackets (`FL, FR, RL, RR`), top-lid `Ø22.5 mm` E-Stop & Pi cooling grille.
- **Internal Layout (`68 mm` headroom):** `Raspberry_Pi_4B`, `ESP32_WROOM_32`, `2× BTS7960`, `3S 18650` pack, `2× Buck` converters, `MPU6050`, and internal wire grommet slots.

---

## 2. Turning-Torque & Verification Summary
- **Turning-Torque Check (`m ≈ 4.0 kg`, `μ_tile ≈ 0.35`):** Required axle torque `~0.10 N·m` (`~1.0 kg·cm`) per motor vs. `JGA25-370` rated `2.5–3.5 kg·cm` → **2.5×+ safety margin** for 180° turns.
- **Automated FreeCAD Checks (`V1`–`V4`):**
  - `V1`: `0.000 mm³` internal board-to-box overlap.
  - `V2`: USB Webcam (`-25°`, `60°` FOV) unobstructed above gimbal & front wall.
  - `V3`: `±15°` rocker-bogie articulation sweep clear (`>20 mm` to box).
  - `V4`: `6×` laser-cut `.dxf` (`3 mm`) + `7×` watertight `.stl` exported.
- **Continuous Asymmetric Wave Simulation (`simulation/p002_terrain_kinematics.csv`):**
  - `36`-frame periodic wave (`λ = 360 mm`, `36 mm` amplitude, `180°` L/R phase offset) → **Peak Rocker Pitch: `5.78°`**, **Peak Body Pitch: `0.34°`** (differential bar keeps chassis/camera level).
