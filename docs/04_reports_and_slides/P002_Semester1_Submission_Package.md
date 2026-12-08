# PERET-002 (`P002`) — Semester 1 Submission & Defense Deliverables Package

**Gate:** `G5` — Defense & Academic Deliverables  
**Reference:** `Allocation_of_Final_Project.pdf` (MTI CS492 — Designing Phase & Final Defense)

---

## 1. Designing Phase Deliverable Map (Semester 1)

| Allocation Requirement | `P002` Artifact | Status |
|---|---|---|
| **Scope, Objectives & Work Plan** | `docs/00_concept_and_bom/P002_Mission_and_BOM.md`, `docs/00_concept_and_bom/P002_Roadmap_and_Work_Plan.md` | Ready |
| **System Analysis & SRS** | `docs/01_analysis_and_srs/P002_SRS.md`, `docs/01_analysis_and_srs/P002_Use_Cases_and_Risks.md` | Ready |
| **Edge AI & Dataset Architecture** | `ai_data/P002_AI_Dataset_and_Model_Plan.md`, `ai_data/dataset.yaml`, `ai_data/train_and_export_onnx.py` | Ready |
| **ROS 2 Node Graph & FSM Design** | `docs/02_architecture_and_icd/P002_System_and_ROS2_Architecture.md`, `software/ros2_ws/src/p002_rover/` | Ready |
| **Targeting & Safety Interlocks** | `docs/02_architecture_and_icd/P002_Hardware_Pinout_and_Serial_ICD.md`, `firmware/include/safety.h` | Ready |
| **MQTT Schema, Backend & DB** | `docs/02_architecture_and_icd/P002_IoT_MQTT_Backend_and_UI_Spec.md`, `software/backend/` | Ready |
| **React Dashboard & Testing Env** | `software/frontend/src/App.jsx`, `simulation/mock_rover.py`, `docs/03_verification_and_tests/P002_Verification_and_Test_Plan.md` | Ready |
| **Chassis CAD & Power Distribution** | `mechanical/P002_Mechanical_Design_and_Kinematics.md`, `mechanical/P002_Fastener_and_Manufacturing_BOM.md`, `mechanical/cad/p002_chassis.FCStd`, `mechanical/cad/laser_cut/*.dxf`, `hardware/P002_Wiring_and_Power_Guide.md` | Ready |
| **CAD Renders & Terrain Sim** | `docs/04_reports_and_slides/cad_views/p002_labeled_architecture.png`, `p002_iso.png`, `p002_open_lid.png`, `p002_terrain_sim.gif/.mp4`, `simulation/p002_terrain_kinematics.csv` | Ready |

---

## 2. Verified Engineering Evidence Log (Pre-Hardware)

| Check | Command / Tool | Observed Result |
|---|---|---|
| **Backend & SQLite WAL Sync** | `pytest -v` (`software/backend/tests/test_backend.py`) | **1 passed** (`/api/health` + per-table `/api/sync`) |
| **ROS 2 FSM, Cooldown, Timeout & CRC** | `pytest -v` (`software/ros2_ws/src/p002_rover/test/test_ros2_core.py`) | **3 passed** (`0x29B1` parity, 5 s cooldown, 500 ms timeout, `RESET_FAULT`) |
| **ESP32 Firmware Host Suite** | `g++ -std=c++17 -Wall -Wextra -Werror firmware/test/test_host.cpp` | **Passed** (`TEST-01`, `TEST-03`, `TEST-11`, `TEST-12`, `TEST-14`) |
| **React Dashboard Build** | `npm run build` (`software/frontend/`) | **Built** (`vite build` in `1.78s`, zero errors) |
| **FreeCAD 6WD Chassis (`V1`–`V4`)** | `freecadcmd mechanical/build_p002_cad.py` | **V1–V4 Passed** (`0.000 mm³` overlap, `60°` FOV clear, `±15°` sweep clear, `6 DXF` + `7 watertight STL`) |
| **Uneven-Terrain Kinematics Sim** | FreeCAD 26.3 + `ffmpeg` (`simulation/p002_terrain_kinematics.csv`) | **36 frames** (`5.78°` max rocker → `0.34°` max body pitch; `p002_terrain_sim.gif/.mp4`) |

---

## 3. Remaining Physical Milestones (Semester 2)
1. **Bench Bring-Up:** Flash `firmware/` to owned `ESP32` + encoder motors (`TEST-01`, `TEST-03`, `TEST-14`).
2. **Pi 4 & Electronics Integration:** Run `YOLOv8n` `320×320` ONNX INT8 benchmark (`TEST-06`) + `BTS7960`/`VL53L0X`/`MPU6050` bench tests (`TEST-02`, `TEST-05`, `TEST-07`, `TEST-11`, `TEST-12`).
3. **Campus Hall Trials:** Cut/print `mechanical/cad/p002_chassis.step`, assemble, and log `TEST-04`, `TEST-08`, `TEST-09`, `TEST-15` for the final June 2027 defense.
