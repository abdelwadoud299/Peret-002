# PERET-002 (`P002`) — Phase 0: Mission Brief, Constraints & Prototype BOM

**Variant Code:** `PERET-002` (`P002`)  
**Status:** Phase 0 Locked (December 2026)  
**Target Milestone:** Analysis, Planning & Design (Semester 1) + Software-First Implementation → Physical Prototype (End of Semester 2)

---

## 1. Mission & Reality Constraints
- **Primary Goal:** A reliable, defense-ready Graduation Project prototype for the MTI CS492 discussion.
- **Team & Management Reality:** Must be **solo-manageable** with clean subsystem boundaries (minimal dependency on unreliable teammates).
- **Budget:** Out-of-pocket / tight budget (no external funding assumed).
- **Target Environment:** University campus & indoor halls — **WiFi and cellular networks are unreliable or blocked in the halls**, so all control and telemetry must work **100% offline / self-contained**.
- **Core Required Behaviors:**
  1. 6WD rocker-bogie mobility with reliable **in-place / differential turning** on campus floors.
  2. **Offline data transmission** (telemetry + status) to an operator station.
  3. **Edge AI / Perception + Lightweight Actuation** (pan-tilt target pointer / LED / buzzer replacing the heavy 5W laser & spray payload).

---

## 2. Inventory vs. Prototype BOM

### Already Owned (On-Hand)
- Motors with encoders (subset/base)
- ESP32 (`WROOM-32`, 38-pin)
- Battery cells (18650)

### Target Prototype BOM (To Acquire / Finalize)
| Subsystem | Component | Qty | Notes |
|---|---|---:|---|
| **Compute & Control** | Raspberry Pi 4 (2GB) *(placeholder SBC)* | 1 | High-level compute, vision, comms |
| | ESP32 (38-pin `WROOM-32`) | 1 | **Owned** — real-time motor/encoder/servo/sensor control |
| **Sensors** | MPU6050 IMU | 1 | Heading/yaw rate & tilt |
| | Distance Sensors (`VL53L0X` / `VL53L1X` or `HC-SR04`) | 4 | Obstacle detection (`XSHUT` or `TCA9548A` if ToF) |
| | USB Webcam | 1 | Vision input for Edge AI |
| | NEO-6M GPS *(optional)* | 1 | Outdoor only; skip if demo stays indoors |
| **Mobility & Chassis** | `JGA25-370` Gearmotors (100–200 RPM) | 6 | Encoders on at least 1 motor per side |
| | Motor Drivers (`BTS7960` or `Cytron MD10C`) | 2 | 1 per side (left/right differential bank) |
| | Wheels (matching motor shafts) | 6 | 6WD configuration |
| | Lightweight 6WD Rocker-Bogie Chassis | 1 | Laser-cut or 3D-printed (reworked for `P002`) |
| **Output / Payload** | Pan-Tilt Bracket + 2× `SG90`/`MG90` Servos (or LED/Buzzer) | 1 | Replaces 5W laser & spray tank |
| **Power & Safety** | 12V 3S 18650 Pack with BMS + Charger | 1 | Built from owned cells + BMS |
| | Buck Converter 5V 3A+ | 1 | Dedicated strictly to Raspberry Pi |
| | Buck Converter 5V | 1 | Dedicated to ESP32 + servos (isolated from Pi rail) |
| | Main Switch / E-Stop Button + Fuse & Holder | 1 | Hardware power cutoff & overcurrent protection |
