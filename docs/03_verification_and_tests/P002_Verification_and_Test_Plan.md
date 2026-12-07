# PERET-002 (`P002`) — Verification Matrix & Software-First Test Plan

**Phase:** 1C — Verification & Test Planning (Patched)  
**Rule:** Every test is placed in the earliest stage where its required hardware exists, and every pass criterion has a numeric target.

---

## 1. Staged Testing Strategy

| Stage | Environment | Hardware Required | Focus |
|---|---|---|---|
| **Stage 1: SIL & Early Risk** | Laptop + Pi 4 (if available) | None (or Pi 4 + webcam only) | MQTT/SQLite/React SIL, CRC-16/FSM unit tests, **Week-1 `YOLOv8n` (`320px`) Pi 4 benchmark** |
| **Stage 2: Desk Bench** | Laptop + Bench Rig | **Owned:** ESP32, encoder motors, 18650 cells | Serial ICD, encoder PID, 200 ms watchdog, `batt_v` ADC, **6WD skid-steer torque check** |
| **Stage 3: Full Bench** | Wheels off ground | + `BTS7960`, `TCA9548A`, 4× `VL53L0X`, `MPU6050`, Pan-Tilt, Pi 4 | `BTS7960` EN cutoff, `TCA9548A` ToF reads, tilt `>25°`, dual-buck isolation, `TARGET_INTERVENE` |
| **Stage 4: Campus Hall** | University floor | Full 6WD Rover + Laptop | Hardware E-Stop, 180° turnaround, `AUTO_PATROL`, `PERET-002-AP` offline sync, battery runtime |

---

## 2. Requirement Traceability Matrix

| Test ID | Covers | Stage | Procedure & Numeric Pass Criteria |
|---|---|---|---|
| **TEST-01** | `FR-SAF-02`, `NFR-03` | Stage 2 | Kill Pi/host serial sender; ESP32 latches `fault=1` (`ESTOP_FAULT`) and zeroes PWM outputs within **≤ 200 ms**. |
| **TEST-02** | `FR-SAF-01`, `FR-SAF-03` | Stage 3 | Trigger HW E-Stop with `BTS7960` loaded; `GPIO39` reads `fault=8`, motor power cuts **≤ 50 ms**, Pi 4 stays up without brownout. |
| **TEST-03** | `FR-MOB-01`, `FR-MOB-02` | Stage 2 | Step `/cmd_vel` (`v=0.20 m/s`); encoder PID settles within **≤ 500 ms** and tracks within **±10%** steady-state error. |
| **TEST-04** | `FR-MOB-03` | Stage 4 | Command 180° differential turn on university tile floor; completes `180° ± 10°` in **≤ 4.0 s** with **0 motor stalls**. |
| **TEST-05** | `FR-MOB-04` | Stage 3 | Read all 4× `VL53L0X` via `TCA9548A` at **≥ 20 Hz**; place obstacle at `180 mm` (`<200 mm`) → ESP32 halts motors (`fault=4`). |
| **TEST-06** | `FR-PER-01..03`, `NFR-01`, `NFR-02` | Stage 1/3 | Run `YOLOv8n` (`320×320` ONNX INT8) on Pi 4 (headless + `zram`); **≥ 5 FPS**, active RAM **< 1.5 GB**, validation **`mAP@50 ≥ 0.75`**. |
| **TEST-07** | `FR-ACT-01..03` | Stage 3 | Trigger `TARGET_INTERVENE`; rover halts, pan-tilt centers within **±15 px (`±5°`)** in **≤ 1.0 s**, LED/buzzer pulses **1.5 s**, **5.0 s** cooldown blocks repeat trigger. |
| **TEST-08** | `FR-IOT-01..03`, `NFR-05` | Stage 1/4 | Connect to WPA2 `PERET-002-AP`; kill rover MQTT client → LWT `"offline"` in UI **≤ 5 s**; refresh UI → retained shadow restores state. |
| **TEST-09** | `FR-IOT-04` | Stage 1/4 | Disconnect Wi-Fi for 30 s during 3 detections + 1 fault; reconnect → `/api/sync` per-table cursors recover **100%** of rows. |
| **TEST-10** | `FR-UI-01` | Stage 1/4 | Verify MJPEG `/video_feed`, teleop D-pad, mode switcher, `batt_v`, 4× ToF bars, and log table in React UI. |
| **TEST-11** | `FR-SAF-01` (Tilt) | Stage 3 | Tilt `MPU6050` **> 25°**; ESP32 latches `fault=2` (`ESTOP_FAULT`) and cuts `BTS7960` `EN=0` within **≤ 100 ms**. |
| **TEST-12** | `UC-05` (`RESET_FAULT`) | Stage 3 | From `ESTOP_FAULT`, clear HW fault and send `RESET_FAULT` (`QoS 2`); rover returns to `IDLE` (`fault=0`). |
| **TEST-13** | `FR-SAF-04` | Stage 1/3 | Stop UI `/cmd/teleop` stream while driving in `MANUAL_TELEOP`; Pi zeroes `/cmd_vel` within **≤ 500 ms**. |
| **TEST-14** | Serial ICD | Stage 2 | Inject corrupted CRC-16 frame over UART; ESP32 drops packet cleanly and logs/ignores without motor glitch. |
| **TEST-15** | `NFR-03`, `NFR-04` | Stage 4 | Press React `ESTOP` (`QoS 2`) → rover halts in **≤ 250 ms**; continuous patrol runtime **≥ 45 min** on 3S 18650 pack. |
