# PERET-002 (`P002`) — Work Breakdown, Execution Strategy & Roadmap

**Status:** Active Roadmap  
**Repository:** `https://github.com/abdelwadoud299/Peret-002`  
**Workflow Rule:** Every completed, verified work unit is committed and pushed immediately to `origin/main`.

---

## 1. Gate-Based Roadmap (`G0` → `G5`)

Instead of brittle calendar dates, `P002` progresses through **6 dependency gates** across Semester 1 (Design + Software-First) and Semester 2 (Hardware + Integration + Defense):

```mermaid
flowchart LR
    G0["G0: Analysis, Specs & ICD\n(DONE)"] --> G1["G1: Early Risk Checks\nYOLOv8n Benchmark + Torque Check"]
    G1 --> G2A["G2-A: SIL + MQTT/FastAPI + React\n(Laptop Only)"]
    G1 --> G2B["G2-B: ESP32 Firmware\n(Owned ESP32 + Motors)"]
    G1 --> G2C["G2-C: Edge AI Model\n(Dataset + ONNX INT8)"]
    G2A --> G3["G3: ROS 2 Humble + Full Bench\n(Pi 4 + BTS7960 + ToF + Gimbal)"]
    G2B --> G3
    G2C --> G3
    G3 --> G4["G4: Mechanical Rework & Hall Trials\n(6WD Chassis + TEST-01..15)"]
    G4 --> G5["G5: Defense Deliverables\n(GP Book + UML + Slides + Demo)"]
```

---

## 2. How to Accomplish Each Gate (Workstream Checklists)

### Gate `G0` — Analysis, Planning & Design Lock *(Completed)*
- [x] Mission brief, BOM & Must/Should/Could cut list (`docs/00_concept_and_bom/P002_Mission_and_BOM.md`)
- [x] SRS, 5-state FSM, Use Cases, Risk Matrix & Allocation alignment (`docs/01_analysis_and_srs/`)
- [x] ROS 2, MQTT/SQLite/React UI, GPIO Pinout & Serial ICD (`docs/02_architecture_and_icd/`)
- [x] Staged Verification Plan `TEST-01..TEST-15` (`docs/03_verification_and_tests/`)
- [x] AI Phenotyping, Domain Shift & Model Plan (`ai_data/P002_AI_Dataset_and_Model_Plan.md`)

---

### Gate `G1` — Early Risk De-Risking *(Do Before Full Hardware Spend)*
- **Goal:** Validate the two assumptions most likely to break the project.
  1. **Pi 4 / CPU Inference Benchmark:** Run `YOLOv8n` (`320×320` ONNX INT8) on Ubuntu 22.04 + `zram` (or Pi 4 if on hand) to confirm `≥ 5 FPS` and `< 1.5 GB` RAM (`TEST-06`).
  2. **6WD Turning-Torque Check:** Test owned encoder motors + 18650 cells under load to confirm `JGA25-370` (100–200 RPM) torque margin before finalizing the chassis wheelbase/tread.

---

### Gate `G2` — Software-First Parallel Build *(No Full Chassis Needed)*

#### Track `G2-A`: Offline IoT, Backend & React UI (`simulation/` + `software/backend/` + `software/frontend/`)
- **How to accomplish:**
  1. Set up local `Mosquitto` config (`1883` TCP + `9001` WS, username/password auth) in `software/backend/`.
  2. Build `FastAPI` + `SQLite` (`PRAGMA journal_mode=WAL;`) with `/api/health`, `/api/sync` (per-table cursors), `/api/interventions`, and `/video_feed`.
  3. Build a Python **SIL Mock Rover** in `simulation/` publishing fake `motion`, `sensors`, `shadow`, `LWT`, and dummy annotated frames.
  4. Build the **React (Vite + Tailwind + `mqtt.js`)** dashboard in `software/frontend/` and verify `TEST-08`, `TEST-09`, `TEST-10`, `TEST-13`.

#### Track `G2-B`: ESP32 Real-Time Firmware (`firmware/`)
- **How to accomplish (using owned ESP32 + encoder motors + 18650 cells):**
  1. Initialize PlatformIO (`WROOM-32`) project in `firmware/`.
  2. Implement newline-delimited JSON + `CRC-16/CCITT-FALSE` parser/serializer (`921600` baud) and host-side CRC unit tests (`TEST-14`).
  3. Implement **200 ms serial link-loss watchdog** (`ESTOP_FAULT` latch, `TEST-01`) + `RESET_FAULT` handler.
  4. Implement quadrature encoder interrupts + closed-loop differential PID (`TEST-03`) + `batt_v` ADC (`GPIO36`).
  5. Add `TCA9548A` + 4× `VL53L0X` (`<200 mm` hard-stop reflex), `MPU6050` (`>25°` tilt fault), `GPIO39` E-Stop sense, and pan-tilt/LED/buzzer drivers.

#### Track `G2-C`: Edge AI Dataset & Model (`ai_data/`)
- **How to accomplish:**
  1. Curate focused 3-class dataset (`weed`, `healthy_leaf`, `diseased_leaf`) + custom photos of potted plants and plastic/printed weed props under indoor lighting.
  2. Train `YOLOv8n` with domain-shift augmentations (brightness/contrast/HSV, flips, mosaic) to hit `mAP@50 ≥ 0.75`.
  3. Export to **ONNX INT8 (`320×320`)** and benchmark latency/RAM.

---

### Gate `G3` — ROS 2 Humble & Full Electronics Bench (`software/ros2_ws/` + `hardware/`)
- **How to accomplish:**
  1. Document wiring schematic, fuse placement (before bucks & drivers), 12V E-Stop relay, and data-only USB cable in `hardware/`.
  2. Build `software/ros2_ws/` packages on Ubuntu 22.04 (ROS 2 Humble): `esp32_bridge_node` (dedicated high-priority heartbeat thread), `vision_yolo_node`, `patrol_nav_node` (`<300 mm` turnaround), `mission_fsm_node` (single FSM authority + 5 s cooldown), and `mqtt_iot_bridge_node` (500 ms teleop timeout).
  3. Configure Pi 4 `PERET-002-AP` (WPA2 hotspot) + heatsink/fan + `zram`.
  4. Run wheels-off-ground bench verification (`TEST-02`, `TEST-05`, `TEST-07`, `TEST-11`, `TEST-12`).

---

### Gate `G4` — Mechanical Rework & Campus Hall Trials (`mechanical/`)
- **How to accomplish:**
  1. Rework lightweight 6WD rocker-bogie CAD in `mechanical/` (compact wheelbase/narrow tread for low-scrub turning, isolated Pi/ESP32 bays, front pan-tilt mount, 4× `VL53L0X` mounts).
  2. Cut/3D-print chassis, assemble, and run **Campus Hall Trials**: `TEST-04` (180° turnaround ≤ 4 s), `TEST-08/09` (offline sync in dead halls), and `TEST-15` (UI E-Stop ≤ 250 ms & ≥ 45 min battery runtime).

---

### Gate `G5` — Final Defense Deliverables (`docs/04_reports_and_slides/`)
- **How to accomplish:**
  1. Export final UML diagrams, verification evidence logs (`TEST-01`–`TEST-15`), and dataset/benchmark charts.
  2. Compile the **Graduation Project Book** and **Final Defense Presentation** aligned with the MTI CS492 rubric (40% Year Work / 30% Quality & Presentation / 30% Oral Discussion).

---

## 3. Git & GitHub Per-Update Workflow

Every completed task or doc update must be pushed to `https://github.com/abdelwadoud299/Peret-002` (`main`):
1. **Verify** the change locally (links valid, code builds, or tests pass).
2. **Commit** with a clear scoped message:
   - `docs(P002): ...` · `feat(firmware): ...` · `feat(backend): ...` · `feat(frontend): ...` · `feat(ros2): ...` · `test(sil): ...`
3. **Push immediately:** `git push origin main`.
