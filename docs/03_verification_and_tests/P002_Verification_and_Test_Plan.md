# PERET-002 (`P002`) — Verification Matrix & Software-First Test Plan

**Phase:** 1C — Verification & Test Planning  
**Goal:** Validate all SRS requirements (`P002_SRS.md`) progressively—starting on a laptop + owned ESP32 before full hardware arrives.

---

## 1. Staged Testing Strategy

| Stage | Environment | Hardware Required | What Gets Verified |
|---|---|---|---|
| **Stage 1: SIL / Host** | Laptop only (`simulation/`) | None | MQTT QoS/LWT/Retain, SQLite Store-and-Forward, React UI, `YOLOv8n` webcam inference, FSM & CRC-16 unit tests |
| **Stage 2: Desk Bench** | Laptop + Bench Rig | **Owned:** ESP32, encoder motors, 18650 cells | Serial ICD (`921600` baud), encoder odometry, PID velocity loop, 200 ms link-loss watchdog |
| **Stage 3: Full Bench** | Wheels off ground | + Pi 4, `BTS7960`, `VL53L0X`, `MPU6050`, Pan-Tilt | `XSHUT` (`0x30..0x33`), dual-buck power isolation, ROS 2 Humble bridge, Pi RAM/FPS budget |
| **Stage 4: Campus Hall** | University floor | Full 6WD Rover + Laptop | Hardware E-Stop, 180° turnaround, `AUTO_PATROL` obstacle stop, `TARGET_INTERVENE`, `PERET-002-AP` offline sync |

---

## 2. Requirement Traceability Matrix

| Test ID | Covers | Stage | Procedure & Pass Criteria |
|---|---|---|---|
| **TEST-01** | `FR-SAF-02`, `NFR-03` | Stage 2 | Unplug USB-UART or kill Pi bridge while motors spin; `BTS7960` `EN` & PWM drop to `0` within **≤ 200 ms** (`fault` bit `1`). |
| **TEST-02** | `FR-SAF-01`, `FR-SAF-03` | Stage 3 | Trigger hardware E-Stop with wheels lifted; motors cut immediately while Pi 4 stays powered without brownout. |
| **TEST-03** | `FR-MOB-01`, `FR-MOB-02` | Stage 2 | Send step `/cmd_vel` (`v=0.20 m/s`); verify Left/Right encoder PID tracks setpoint within ±10% steady-state error. |
| **TEST-04** | `FR-MOB-03` | Stage 4 | Command 180° turn in `MANUAL_TELEOP` & `AUTO_PATROL` on university tile floor; rover completes turn without stalling. |
| **TEST-05** | `FR-MOB-04` | Stage 3 | Verify all 4× `VL53L0X` boot via `XSHUT` at `0x30..0x33`; place obstacle <30 cm in front → rover halts locally. |
| **TEST-06** | `FR-PER-01..03`, `NFR-01`, `NFR-02` | Stage 1/3 | Run `YOLOv8n` INT8 on Pi 4 (2GB headless + 2 GB swap) with webcam & plant/weed props; **≥ 5 FPS**, active RAM **< 1.5 GB**. |
| **TEST-07** | `FR-ACT-01`, `FR-ACT-02` | Stage 3 | Trigger `TARGET_INTERVENE` on detection; rover halts, pan-tilt centers on `(dx, dy)`, LED/buzzer pulses, then resumes. |
| **TEST-08** | `FR-IOT-01..03`, `NFR-04` | Stage 1/4 | Connect laptop to `PERET-002-AP` (no internet). Verify `QoS 0/1/2`, kill rover client → LWT `"offline"` appears in React UI; refresh UI → retained shadow restores state. |
| **TEST-09** | `FR-IOT-04` | Stage 1/4 | Disconnect laptop Wi-Fi for 30 s while triggering 3 detections; reconnect → React calls `/api/sync` and displays all 3 missed events. |
| **TEST-10** | `FR-UI-01` | Stage 1/4 | Verify live MJPEG stream, teleop D-pad, mode switcher, telemetry gauges, and `QoS 2` UI E-Stop button in React dashboard. |
