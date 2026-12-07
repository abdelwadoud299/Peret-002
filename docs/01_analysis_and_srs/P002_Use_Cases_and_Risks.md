# PERET-002 (`P002`) — Use Cases, Risk Matrix & Allocation Alignment

**Phase:** 1A — Analysis & Requirements  
**Reference:** `01_Admin_Allocation_and_Guides/Allocation_of_Final_Project.pdf`

---

## 1. Core Use Cases (Defense Demo Scenarios)

| ID | Use Case | Trigger / Actor | Main Flow | Postcondition |
|---|---|---|---|---|
| **UC-01** | **Manual Teleop & Turnaround** | Operator (React UI) | Operator switches FSM to `MANUAL_TELEOP`, drives forward, and commands a 180° differential turn. Pi sends `/cmd_vel` → ESP32 PID drives L/R banks → odometry streams back over MQTT `QoS 0`. | Rover turns cleanly in place; UI shows live velocity & heading. |
| **UC-02** | **Autonomous Patrol & Obstacle Turnaround** | Operator / Autonomous FSM | Operator selects `AUTO_PATROL`. Rover drives forward while monitoring 4× distance sensors. When front distance < threshold, ESP32 halts, executes a turnaround maneuver, and resumes patrol. | Rover navigates university floor without collisions. |
| **UC-03** | **Live Target Detection & Safe Actuation** | USB Webcam + `YOLOv8n` | During `AUTO_PATROL` (or `MANUAL_TELEOP` assist), `YOLOv8n` detects a weed/diseased-leaf prop. FSM enters `TARGET_INTERVENE`, halts motors, aims pan-tilt servos, pulses Target LED/Buzzer, and logs event to SQLite + MQTT `QoS 1`. | Event appears in React Intervention Log; rover resumes safely. |
| **UC-04** | **Offline Store-and-Forward Sync** | Campus Signal Loss / UI Reconnect | Laptop temporarily disconnects from `PERET-002-AP`. LWT marks client offline; Pi continues logging detections/telemetry to SQLite. On reconnect, React fetches missed records via FastAPI REST + retained MQTT shadow. | Zero data loss despite connection drops. |
| **UC-05** | **Emergency Stop & Link-Loss Fault** | Hardware Button / UI E-Stop / Serial Drop | Hardware E-Stop cuts motor power, OR UI sends `QoS 2` E-Stop, OR Pi↔ESP32 serial stalls >200 ms. ESP32 enters `ESTOP_FAULT`, zeroes PWM, and reports fault state. | Rover halts immediately; requires explicit reset to `IDLE`. |

---

## 2. Risk & Mitigation Matrix

| Risk | Likelihood | Impact | Mitigation in `P002` |
|---|---|---|---|
| **University halls block Wi-Fi/cellular** | High | High | Pi 4 hosts self-contained `PERET-002-AP` + local `Mosquitto` + SQLite Store-and-Forward. *(Sub-GHz RF link remains an optional Phase 2 add-on if 2.4 GHz is congested.)* |
| **Teammate unavailability / solo bottleneck** | High | High | Strict modular interfaces (Serial ICD + MQTT topics + ROS 2 nodes) + software-first bench/sim testing so core system works independently. |
| **Pi 4 (2GB) RAM exhaustion** | Medium | High | Run Ubuntu 22.04 Server **headless** (no desktop GUI), configure 2 GB swap, run `YOLOv8n` quantized (ONNX/TFLite INT8), and keep React UI on the operator laptop. |
| **6WD skid-steer scrub stalls `JGA25-370` motors** | Medium | High | Rework mechanical chassis with compact wheelbase, narrow tread, and low-friction wheels; test turning torque early before final frame cut. |
| **Servo stall causes Pi 4 brownout** | Medium | High | Isolate Pi 4 on a dedicated `5V 3A+` buck converter; power ESP32 + servos from a separate `5V` buck. |
| **Tight out-of-pocket budget** | High | Medium | Reuse owned ESP32, encoder motors, and 18650 cells; replace 5W laser + spray tank with pan-tilt LED/buzzer; defer optional GPS. |

---

## 3. Alignment with MTI Allocation Paper (`Allocation_of_Final_Project.pdf`)

`P002` satisfies the official CS492 rubric while adapting physical constraints for a safe, budget-realistic indoor defense:

| Allocation Requirement | `PERET-002` (`P002`) Implementation | Defense Justification |
|---|---|---|
| **Edge AI Crop Disease & Weed Detection** | `YOLOv8n` INT8 (ONNX/TFLite) on Pi 4 + USB Webcam | Real-time on-device inference with zero cloud dependency. |
| **ROS 2 Autonomous Navigation** | ROS 2 Humble (`/cmd_vel`, `/odom`, `/imu/data`, `/range/*`, FSM) | Industry-standard robotics middleware; obstacle turnaround & patrol. |
| **Precision Laser Targeting + Safety Interlocks** | 2-DOF Pan-Tilt + Target LED/Buzzer + E-Stop + Tilt/Watchdog interlocks | Identical control loop & safety architecture without Class-4 laser hazards indoors. |
| **GPS Geo-Tagging & Field Health Map** | Local/simulated coordinates + optional `NEO-6M` outdoors | Full data model & map UI demonstrated even when indoor GPS has no lock. |
| **MQTT Telemetry + Web Dashboard** | Local `Mosquitto` (QoS, LWT, Retain) + FastAPI/SQLite + **React** UI | Directly showcases IoT resilience and supervisor-preferred React frontend. |
