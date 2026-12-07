# PERET-002 (`P002`) — Use Cases, Risk Matrix & Allocation Alignment

**Phase:** 1A — Analysis & Requirements (Patched)  
**Reference:** `01_Admin_Allocation_and_Guides/Allocation_of_Final_Project.pdf` (local workspace)

---

## 1. Core Use Cases (Defense Demo Scenarios)

| ID | Use Case | Trigger / Actor | Main Flow | Postcondition |
|---|---|---|---|---|
| **UC-01** | **Manual Teleop & Turnaround** | Operator (React UI) | Operator sets `MANUAL_TELEOP`, drives forward, and commands 180° turn. If UI drops >500 ms, Pi zeroes `/cmd_vel`. | Clean turn; safe stop on link drop. |
| **UC-02** | **Autonomous Patrol & Turnaround** | Pi `patrol_nav_node` | In `AUTO_PATROL`, rover cruises at `0.20 m/s`. When Pi sees `fl`/`fr` ToF `< 300 mm`, Pi commands a 180° turnaround. (`ESP32` keeps `< 200 mm` as hard-stop reflex.) | Obstacle avoided; patrol resumes. |
| **UC-03** | **Live Target Detection & Cooldown** | `vision_yolo_node` | On detection (`conf ≥ 0.55`), `mission_fsm_node` enters `TARGET_INTERVENE`, halts, aims pan-tilt (`±5°`), pulses LED/Buzzer (`1.5 s`), logs to SQLite/MQTT `QoS 1`, sets **5 s cooldown**, and returns to previous mode. | Event logged; no repeat trigger. |
| **UC-04** | **Offline Store-and-Forward Sync** | UI Disconnect / Reconnect | Laptop drops in dead hall; LWT sets `"offline"`. Pi logs interventions, telemetry, and faults to SQLite (WAL). On reconnect, React calls `/api/sync` with per-table cursors. | Zero data loss across all 3 tables. |
| **UC-05** | **E-Stop, Watchdog & Fault Reset** | HW E-Stop / UI `QoS 2` / >200 ms Loss / Tilt >25° | `ESP32` cuts `BTS7960` `EN=0` and latches `ESTOP_FAULT`. Operator clears physical fault and sends `RESET_FAULT` (`QoS 2`) from React UI. | Safe halt; controlled recovery to `IDLE`. |

---

## 2. Risk & Mitigation Matrix

| Risk | Likelihood | Impact | Mitigation in `P002` |
|---|---|---|---|
| **University halls block Wi-Fi/cellular** | High | High | WPA2 `PERET-002-AP` + local `Mosquitto` + SQLite WAL Store-and-Forward. |
| **Teammate unavailability** | High | High | Must/Should/Could cut list + modular Serial/MQTT/ROS 2 contracts. |
| **`YOLOv8n` too slow or OOM on Pi 4 (2GB)** | High | High | Benchmark `320×320` ONNX INT8 in Week 1; headless Ubuntu + `zram`; dedicated heartbeat thread. |
| **6WD skid-steer stalls `JGA25-370` motors** | Medium | High | Early turning-torque bench test + compact wheelbase/narrow tread. |
| **Power / pinout electrical faults** | Medium | High | Main fuse before bucks; DC relay for E-Stop; data-only USB cable; 3.3V-safe encoder inputs. |

---

## 3. Honest Alignment with MTI Allocation Paper

| Allocation Deliverable | `P002` Status | Defense Framing |
|---|---|---|
| **Edge AI Disease & Weed Detection** | **In Scope (Should)** | `YOLOv8n` (`320×320` ONNX INT8) on potted plants/weed props (`mAP@50 ≥ 0.75`). |
| **ROS 2 Base & Autonomous Patrol** | **In Scope (Must/Should)** | ROS 2 Humble base control, odometry, and reactive ToF obstacle turnaround (not full SLAM/Nav2). |
| **Laser Targeting & Safety Interlocks** | **Adapted (Should)** | 2-DOF Pan-Tilt + Target LED/Buzzer + E-Stop + Tilt/Watchdog interlocks (safe indoor proxy). |
| **GPS Geo-Tagging & Health Map** | **Deferred (`Could`)** | Optional `NEO-6M` + Health Map cut from MVP unless indoor schedule permits; intervention log covers reporting. |
| **MQTT Telemetry + Web Dashboard** | **In Scope (Must)** | Authenticated `Mosquitto` (QoS 0/1/2, LWT, Retain) + `FastAPI`/SQLite + **React** UI. |
