# PERET-002 (`P002`) — Lightweight 6WD Rocker-Bogie Mechanical Design

**Phase:** `G4` — Mechanical Rework  
**Design Goal:** Downsize from the heavy `29.2 kg` v0.5 aluminum field rover to a **low-cost, laser-cut / 3D-printed `~3.5–4.2 kg` campus prototype** driven by 6× `JGA25-370` gearmotors (100–200 RPM) that can **turn 180° in place** on university tile floors without stalling.

---

## 1. Key Mechanical Dimensions & Turning-Scrub Optimization
- **Overall Footprint:** `380 mm` (L) × `390 mm` (W) × `230 mm` (H)
- **Axle-to-Axle Wheelbase (`L_wb`):** `300 mm` (compact to minimize 6WD skid-steer lateral scrub)
- **Track Width (`W_track`):** `340 mm` (`170 mm` half-track)
- **Wheels:** `6× Ø85 mm × 32 mm` (narrow low-scrub profile; `R = 42.5 mm`)
- **Belly Ground Clearance:** `75 mm`
- **Frame Material:** `4 mm` laser-cut acrylic/plywood main deck + `M4` standoffs + 3D-printed PLA/PETG rocker-bogie joints & motor clamps

### Turning-Torque Check (`m = 4.0 kg`, `μ_tile ≈ 0.35`)
- Normal load per wheel: `N_w = (4.0 × 9.81) / 6 = 6.54 N`
- Worst-case skid-steer scrub force per outer wheel: `F_scrub ≈ μ_tile × N_w = 2.29 N`
- Required axle torque per motor: `T_w = F_scrub × 0.0425 m ≈ 0.10 N·m` (`~1.0 kg·cm`)
- `JGA25-370` (150 RPM @ 12V) rated continuous torque is `~2.5–3.5 kg·cm` (`0.25–0.35 N·m`) → **2.5×+ safety factor** for smooth indoor 180° turns.

---

## 2. Subsystem Mounting Layout
- **Center Electronics Bay:** 3S 18650 pack on bottom deck (low CoG), `2× BTS7960` + `ESP32` + dual bucks on middle shelf, **Raspberry Pi 4 (2GB) + fan** on top ventilated plate, **Main E-Stop button** on rear-top deck.
- **Front Payload:** 2-DOF `SG90/MG90` pan-tilt bracket + Target LED/Buzzer + USB Webcam (`150 mm` forward view).
- **4× `VL53L0X` ToF Mounts:** Front-Left (`fl`), Front-Right (`fr`), Rear-Left (`rl`), Rear-Right (`rr`) recessed `10 mm` inside bumper corners.
