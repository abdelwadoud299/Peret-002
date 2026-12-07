# PERET-002 (`P002`) — System & Software Requirements Specification (SRS)

**Phase:** 1A — Analysis & Requirements  
**Status:** Locked Baseline  
**Target Platform:** 6WD Rocker-Bogie Rover (`Raspberry Pi 4 2GB` + `ESP32 WROOM-32`)  
**Middleware & Stack:** ROS 2 Humble (Ubuntu 22.04 Headless) · Mosquitto MQTT · FastAPI + SQLite · React  

---

## 1. System Overview & Operating Modes

`PERET-002` is a self-contained, offline-first autonomous agricultural rover prototype designed for the MTI CS492 Graduation Project defense. It demonstrates real-time Edge AI perception, 6WD differential mobility (including in-place turnaround), safe pan-tilt target actuation, and resilient IoT telemetry without relying on campus Wi-Fi or internet access.

### Operating Modes (5-State FSM)
| State | Description | Motor Outputs | Pan-Tilt Payload |
|---|---|---|---|
| **`IDLE`** | Safe boot / disarmed state. Telemetry active; waiting for operator mode selection. | Disabled (`0%`) | Centered, LED/Buzzer OFF |
| **`MANUAL_TELEOP`** | Operator drives rover and pan-tilt directly from the React dashboard (live-demo fallback). | Active (from `/cmd_vel`) | Active (manual or auto-assist) |
| **`AUTO_PATROL`** | Rover drives forward, monitors distance sensors, and executes an obstacle-avoidance **turnaround** when blocked. | Active (autonomous) | Scanning / neutral |
| **`TARGET_INTERVENE`** | Triggered on `YOLOv8n` detection above confidence threshold: rover pauses, aims pan-tilt at target, pulses LED/Buzzer, logs event, then resumes. | Halted (`0%`) | Tracking + LED/Buzzer pulse |
| **`ESTOP_FAULT`** | Triggered by hardware E-Stop, UI E-Stop, tilt >25°, or Pi↔ESP32 heartbeat timeout (>200 ms). | Hard-cut / `0%` | Disabled |

---

## 2. Functional Requirements

### 2.1 Mobility & Real-Time Control (`FR-MOB`)
- **FR-MOB-01:** The `ESP32` shall drive 6× `JGA25-370` gearmotors grouped into Left and Right differential banks via 2× motor drivers (`BTS7960` or `Cytron MD10C`).
- **FR-MOB-02:** The `ESP32` shall run closed-loop PID velocity control using quadrature encoder feedback (at least 1 encoder per side) and publish wheel odometry (`v`, `ω`) to the Pi.
- **FR-MOB-03:** The rover shall execute reliable **in-place differential turns** (including 180° turnaround) on smooth and semi-rough university hall floors.
- **FR-MOB-04:** The `ESP32` shall read 4× distance sensors (`HC-SR04` or `VL53L0X`) and `MPU6050` IMU data at deterministic intervals (≥ 20 Hz) and enforce an immediate local stop if an obstacle is within the safety threshold.

### 2.2 Edge AI & Perception (`FR-PER`)
- **FR-PER-01:** A ROS 2 Humble node on the Raspberry Pi 4 shall capture frames from the USB webcam and run quantized `YOLOv8n` inference (ONNX Runtime / TFLite INT8) entirely on-device.
- **FR-PER-02:** The perception model shall classify 2–4 focused target classes (e.g., `weed`, `healthy_leaf`, `diseased_leaf`) suitable for live testing with potted plants and physical/printed weed props.
- **FR-PER-03:** The perception node shall publish bounding boxes, class labels, confidence scores, and normalized target center offsets `(dx, dy)` to ROS 2 topics and the MJPEG/annotated video stream.

### 2.3 Safe Actuation & Payload (`FR-ACT`)
- **FR-ACT-01:** A 2-DOF pan-tilt bracket (`2× SG90/MG90` servos) with a **Target LED + Buzzer** shall replace the Class-4 5W laser for safe indoor university demonstrations.
- **FR-ACT-02:** Upon entering `TARGET_INTERVENE`, the Pi shall compute pan-tilt angle commands from `(dx, dy)` and command the `ESP32` to aim and pulse the Target LED/Buzzer for a fixed dwell time.

### 2.4 IoT Telemetry, Offline Networking & Backend (`FR-IOT`)
- **FR-IOT-01:** The Raspberry Pi 4 shall host a **standalone local Wi-Fi Access Point (`PERET-002-AP`)** and local `Mosquitto` MQTT broker so all communications work in university halls with zero internet or campus Wi-Fi.
- **FR-IOT-02:** The MQTT layer shall implement **QoS differentiation**:
  - `QoS 0`: High-rate telemetry (odometry, IMU, distance sensors, battery/system stats).
  - `QoS 1`: Mode switches, target intervention logs, and configuration updates.
  - `QoS 2` (or `QoS 1` + sequence ID): Emergency Stop (`ESTOP`) commands.
- **FR-IOT-03:** The rover MQTT client shall configure a **Last Will & Testament (LWT)** on `peret002/status/availability` (`offline`) and publish **Retained** state messages on `peret002/state/shadow`.
- **FR-IOT-04:** A FastAPI + **SQLite** backend on the Pi shall persist all detections, interventions, and telemetry snapshots locally (**Store-and-Forward**), allowing the React dashboard to sync missed events after any disconnect.

### 2.5 Operator Frontend (`FR-UI`)
- **FR-UI-01:** A **React** web dashboard (connecting over MQTT-over-WebSockets + FastAPI REST) shall display:
  - Live annotated camera stream.
  - Real-time rover telemetry (speed, IMU tilt, 4× distance sensors, FSM state, link status via LWT).
  - Manual teleop controls, mode selector, and prominent **E-Stop** button.
  - Intervention log & offline-synced session history / health-map summary.

### 2.6 Safety & Watchdogs (`FR-SAF`)
- **FR-SAF-01:** A physical main switch / E-Stop button + inline fuse shall cut motor power independently of software.
- **FR-SAF-02:** The `ESP32` shall enforce a **200 ms link-loss watchdog** on the Pi↔ESP32 serial link; if heartbeats stop, motors are immediately disabled and the rover transitions to `ESTOP_FAULT`.
- **FR-SAF-03:** The 5V power rail for the Raspberry Pi (`5V 3A+` buck) shall be physically isolated from the `ESP32` + servo 5V buck to prevent servo stall brownouts.

---

## 3. Non-Functional Requirements (`NFR`)

| ID | Category | Target | Rationale |
|---|---|---|---|
| **NFR-01** | **Edge AI Latency** | ≥ 5–10 FPS on Pi 4 (2GB) CPU (`YOLOv8n` INT8) | Smooth enough for pause-and-aim demo without GPU |
| **NFR-02** | **Pi 4 Memory Budget** | Headless Ubuntu 22.04 + 2 GB swap; < 1.5 GB active RAM | Prevents OOM crashes on 2 GB Pi 4 |
| **NFR-03** | **Watchdog Cutoff** | ≤ 200 ms from serial loss to motor stop | Prevents runaway rover during software hang |
| **NFR-04** | **Offline Autonomy** | 100% functional with zero internet / campus Wi-Fi | Required for dead-signal university halls |
| **NFR-05** | **Maintainability** | Modular ROS 2 + MQTT boundaries, testable without full chassis | Enables solo/small-team execution & desk testing |
| **NFR-06** | **Power Isolation** | Dedicated 5V 3A+ buck for Pi; separate 5V buck for ESP32/servos | Eliminates undervoltage reboots |
