# PERET-002 (`P002`) — System & Software Requirements Specification (SRS)

**Phase:** 1A — Analysis & Requirements (Patched)  
**Stack (Locked):** ROS 2 Humble (Ubuntu 22.04 Headless + `zram`) · `YOLOv8n` (`320×320` ONNX INT8) · `Mosquitto` MQTT · `FastAPI` + `SQLite` (WAL) · `React`  

---

## 1. Single-Authority Operating Modes (Pi `mission_fsm_node`)

The **Pi `mission_fsm_node`** is the single FSM authority. The `ESP32` maintains only a low-level safety latch (`ARMED` vs `ESTOP_FAULT`).

| State | Description | Return / Exit |
|---|---|---|
| **`IDLE`** | Safe boot / disarmed state. Telemetry live; motors disabled. | → `MANUAL_TELEOP` or `AUTO_PATROL` |
| **`MANUAL_TELEOP`** | Operator drives via React UI (`/cmd/teleop`). **500 ms UI teleop timeout** zeroes velocity. | → `IDLE`, `TARGET_INTERVENE` (optional assist) |
| **`AUTO_PATROL`** | Pi `patrol_nav_node` cruises (`0.20 m/s`); executes 180° turnaround when ToF `< 300 mm`. | → `IDLE`, `TARGET_INTERVENE` |
| **`TARGET_INTERVENE`** | On `YOLOv8n` detection (`conf ≥ 0.55`): halts, aims pan-tilt (`±5°`), pulses LED/Buzzer (1.5 s), logs event, starts **5 s target cooldown**, then returns to **previous active mode** (`AUTO_PATROL` or `MANUAL_TELEOP`). | → Previous mode |
| **`ESTOP_FAULT`** | Hardware E-Stop, UI E-Stop (`QoS 2`), tilt `> 25°`, or Pi↔ESP32 watchdog `> 200 ms`. | → `IDLE` via explicit `RESET_FAULT` |

---

## 2. Functional Requirements

### 2.1 Mobility & Real-Time Control (`FR-MOB`)
- **FR-MOB-01:** `ESP32` drives 6× `JGA25-370` motors in Left/Right banks via 2× `BTS7960` drivers.
- **FR-MOB-02:** `ESP32` runs closed-loop PID velocity control from quadrature encoders and publishes odometry (`v`, `ω`) at 20–50 Hz.
- **FR-MOB-03:** Rover executes reliable in-place **180° differential turns** (`≤ 4 s`) on university tile/concrete floors.
- **FR-MOB-04:** `ESP32` reads 4× `VL53L0X` (`fl, fr, rl, rr` via `TCA9548A`) and `MPU6050` at ≥ 20 Hz, enforcing a local emergency hard-stop if front distance `< 200 mm`. (Planned turnaround at `< 300 mm` is handled by Pi `patrol_nav_node`.)

### 2.2 Edge AI & Perception (`FR-PER`)
- **FR-PER-01:** `vision_yolo_node` runs `YOLOv8n` (`320×320` **ONNX Runtime INT8**) on USB webcam frames.
- **FR-PER-02:** Model classifies 2–4 focused classes (`weed`, `healthy_leaf`, `diseased_leaf` — capturing phenotyping cues such as chlorosis, necrosis, and lesion morphology) trained with domain-shift augmentations per `ai_data/P002_AI_Dataset_and_Model_Plan.md`, targeting **`mAP@50 ≥ 0.75`**.
- **FR-PER-03:** Publishes detections (`conf ≥ 0.55`), normalized offsets `(dx, dy)`, and annotated frames for `/video_feed`.

### 2.3 Safe Actuation (`FR-ACT`)
- **FR-ACT-01:** 2-DOF pan-tilt (`2× SG90/MG90`) + Target LED/Buzzer replaces the 5W laser.
- **FR-ACT-02:** In `TARGET_INTERVENE`, Pi commands pan-tilt to center within `±15 px` (`±5°`) and pulses LED/Buzzer for `1.5 s`.
- **FR-ACT-03:** After intervention, a **5.0 s cooldown** prevents re-triggering on the same target immediately upon resuming.

### 2.4 IoT, Offline Networking & Backend (`FR-IOT`)
- **FR-IOT-01:** Pi 4 hosts WPA2-secured Wi-Fi AP (`PERET-002-AP`) and authenticated `Mosquitto` broker.
- **FR-IOT-02:** MQTT QoS: `QoS 0` (telemetry), `QoS 1` (mode/interventions), `QoS 2` (`ESTOP` & `RESET_FAULT`).
- **FR-IOT-03:** Rover MQTT client uses **LWT** (`peret002/status/availability` → `"offline"`) and **Retained** shadow (`peret002/state/shadow`).
- **FR-IOT-04:** `FastAPI` + `SQLite` (WAL mode) stores all interventions, 1 Hz telemetry snapshots, and fault events, exposing `/api/sync` with **per-table cursors** for Store-and-Forward recovery.

### 2.5 Operator Frontend (`FR-UI`)
- **FR-UI-01:** **React** dashboard displays live annotated `/video_feed`, LWT link status, FSM state, `batt_v`, 4× ToF bars, teleop D-pad, `RESET FAULT`, `ESTOP` (`QoS 2`), and synced Intervention/Fault log.

### 2.6 Safety & Watchdogs (`FR-SAF`)
- **FR-SAF-01:** Main fuse protects both `BTS7960`s and both bucks; hardware E-Stop cuts motor power via DC-rated switch/relay and is sensed by `ESP32` (`GPIO39`).
- **FR-SAF-02:** `ESP32` enforces a **200 ms Pi↔ESP32 serial watchdog** (fed by a dedicated high-priority heartbeat thread on Pi).
- **FR-SAF-03:** Power isolation: Pi on Buck #1 (`5V 3A+`); `ESP32` + servos on Buck #2 (`5V`); **data-only USB cable** (no 5V VBUS) between Pi and `ESP32`.
- **FR-SAF-04:** **500 ms UI teleop timeout** on Pi zeroes `/cmd_vel` if laptop drops while driving in `MANUAL_TELEOP`.

---

## 3. Non-Functional Requirements (`NFR`)

| ID | Category | Target |
|---|---|---|
| **NFR-01** | **Edge AI Speed** | **≥ 5 FPS** on Pi 4 (2GB) CPU (`YOLOv8n` `320×320` ONNX INT8) |
| **NFR-02** | **Pi 4 Memory** | Ubuntu 22.04 Headless + `zram`; active RAM **< 1.5 GB** |
| **NFR-03** | **Watchdog / E-Stop** | Pi↔ESP32 cutoff **≤ 200 ms**; UI teleop timeout **≤ 500 ms** |
| **NFR-04** | **Battery Runtime** | **≥ 45 min** continuous patrol on 3S 18650 pack |
| **NFR-05** | **Offline Autonomy** | 100% functional with zero internet / campus Wi-Fi |
