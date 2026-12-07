# PERET-002 (`P002`) — Phase 0: Mission Brief, Scope Cut List & Prototype BOM

**Variant Code:** `PERET-002` (`P002`)  
**Status:** Phase 0 Locked (Patched)  
**Target:** Solo-manageable, low-budget, defense-ready 6WD rover prototype

---

## 1. Mission & Reality Constraints
- **Primary Goal:** Defense-ready Graduation Project prototype for MTI CS492.
- **Team Reality:** Must be **solo-manageable** with strict modular boundaries.
- **Budget:** Out-of-pocket / tight budget (no external funding).
- **Environment:** University campus & halls where campus Wi-Fi/cellular are unavailable; all networking must be **100% self-contained**.

---

## 2. Scope Control: Must / Should / Could Cut List

| Priority | Scope Item | Cut Rule |
|---|---|---|
| **MUST** | 6WD differential drive + 180° turnaround (`ESP32` + `BTS7960` + encoders) | Never cut — core mobility |
| **MUST** | Safety: Hardware E-Stop relay/switch, fuse, 200 ms Pi↔ESP32 watchdog, 500 ms UI teleop timeout | Never cut — safety gate |
| **MUST** | Offline `PERET-002-AP` (WPA2) + `Mosquitto` MQTT (QoS 0/1/2, LWT, Retain) + React Teleop/Telemetry/E-Stop UI | Never cut — core IoT demo |
| **SHOULD** | `YOLOv8n` (`320×320` ONNX INT8) detection + Pan-Tilt LED/Buzzer + `AUTO_PATROL` obstacle turnaround | Keep; simplify to `MANUAL` + static detection if short on time |
| **SHOULD** | SQLite (WAL) Store-and-Forward `/api/sync` | Keep; core offline resilience proof |
| **COULD** | `NEO-6M` GPS + Field Health Map UI panel | **Cut first** if indoor-only or behind schedule |

---

## 3. Prototype BOM (Locked Baseline)

### Already Owned (On-Hand)
- Motors with encoders (subset/base) · `ESP32 WROOM-32` (38-pin) · `18650` battery cells

### Target Prototype BOM
| Subsystem | Component | Qty | Notes |
|---|---|---:|---|
| **Compute** | Raspberry Pi 4 (2GB) + **Heatsink/Fan** | 1 | Ubuntu 22.04 Server Headless + `zram` + ROS 2 Humble |
| | `ESP32` (38-pin `WROOM-32`) | 1 | **Owned** — real-time control & safety latch |
| **Sensors** | `MPU6050` IMU | 1 | Tilt cutoff (`>25°`) & yaw rate |
| | `VL53L0X` ToF Distance Sensors (`fl, fr, rl, rr`) | 4 | **Locked** — isolated via `TCA9548A` |
| | `TCA9548A` I2C Multiplexer | 1 | **Locked** — frees ESP32 GPIOs & isolates noisy ToF lines |
| | USB Webcam | 1 | Vision input for `YOLOv8n` |
| | `NEO-6M` GPS *(Could / Optional)* | 1 | Skip if demo stays indoors |
| **Mobility** | `JGA25-370` Gearmotors (100–200 RPM) | 6 | Encoders on ≥1 motor per side (3.3V-safe / level-shifted) |
| | `BTS7960` Motor Drivers (43A) | 2 | **Locked** — 1 per differential bank |
| | Wheels + Reworked Light 6WD Rocker-Bogie Chassis | 6 / 1 | Laser-cut or 3D-printed |
| **Payload** | Pan-Tilt Bracket + 2× `SG90`/`MG90` + LED/Buzzer | 1 | Safe indoor replacement for 5W laser |
| **Power & Safety** | 12V 3S 18650 Pack + BMS + Charger | 1 | Built from owned cells |
| | Main Fuse + Holder | 1 | Placed **before** drivers AND buck converters |
| | E-Stop Switch + 12V DC Relay (contactor) | 1 | Cuts motor power; `GPIO39` sense |
| | Buck #1 (`5V 3A+`) & Buck #2 (`5V`) | 2 | #1 dedicated to Pi 4; #2 to ESP32 + servos |
