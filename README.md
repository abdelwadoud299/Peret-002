# PERET-002 (`P002`)

Autonomous 6WD Rocker-Bogie Agricultural Rover Prototype — **MTI CS492 Graduation Project (2026–2027)**

> **Variant Registry:** See [`../VARIANTS.md`](../VARIANTS.md) (local workspace) for how `P002` relates to earlier variants (`AgriBot-Vision`, `AgriEdge`, `AgriGuard`, `PERET-Lean`, `PERET 6WD v0.5`).

---

## Repository Structure

```text
Peret-002/
├── docs/                          # Lifecycle documentation, plans, specs & reports
│   ├── 00_concept_and_bom/        # Mission brief, constraints & prototype BOM
│   ├── 01_analysis_and_srs/       # SRS, Use Cases, Risk Matrix & Allocation alignment
│   ├── 02_architecture_and_icd/   # 4-layer architecture, ROS 2 graph, MQTT schema, Serial ICD, UI spec
│   ├── 03_verification_and_tests/ # Verification matrix, SIL/bench/field test plans
│   └── 04_reports_and_slides/     # Semester reports, UML diagrams & defense slides
├── firmware/                      # ESP32 (WROOM-32) real-time control (PlatformIO / C++)
├── software/                      # High-level compute, IoT backend & operator UI
│   ├── ros2_ws/                   # ROS 2 Humble workspace (bridge, perception, FSM, nav)
│   ├── backend/                   # Local Mosquitto MQTT config, FastAPI & SQLite store-and-forward
│   └── frontend/                  # React (Vite + Tailwind + MQTT-over-WS) operator dashboard
├── hardware/                      # Electronics: pinouts, wiring diagrams, KiCad & power budget
├── mechanical/                    # Reworked 6WD rocker-bogie CAD (FreeCAD/STEP/STL) & kinematics
├── ai_data/                       # Dataset manifests, YOLOv8n training scripts & ONNX/TFLite exports
└── simulation/                    # Software-in-the-loop (SIL) mock rover & physics/control sims
```

## Locked Stack & Hardware Baseline
- **Compute & Control:** Raspberry Pi 4 (2GB, Ubuntu 22.04 Server + **ROS 2 Humble**) ↔ `ESP32 WROOM-32` (framed USB-UART + CRC + 200 ms watchdog)
- **Mobility & Sensors:** 6× `JGA25-370` encoder gearmotors, 2× `BTS7960` drivers, 4× `VL53L0X` ToF (`XSHUT`), `MPU6050` IMU, USB webcam
- **Safe Actuation:** 2-DOF Pan-Tilt (`SG90`/`MG90`) + Target LED/Buzzer
- **IoT & Frontend:** Self-contained Pi Wi-Fi AP (`PERET-002-AP`) + `Mosquitto` **MQTT** (QoS 0/1/2, LWT, Retain) + `FastAPI`/`SQLite` + **React** Dashboard
- **Workflow:** Completing 100% of Analysis, Planning, and Design (`docs/`) before implementation, with every verified update committed and pushed to `origin/main`.
- **Roadmap & Work Plan:** See [`docs/00_concept_and_bom/P002_Roadmap_and_Work_Plan.md`](./docs/00_concept_and_bom/P002_Roadmap_and_Work_Plan.md) for gates `G0`–`G5` and workstream checklists.
