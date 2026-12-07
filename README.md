# PERET-002 (`P002`)

Active repository and workspace for the **`PERET-002`** Graduation Project prototype.

> **Variant Registry:** See [`../VARIANTS.md`](../VARIANTS.md) for how `P002` relates to earlier variants (`AgriBot-Vision`, `AgriEdge`, `AgriGuard`, `PERET-Lean`, `PERET 6WD v0.5`).

## Lifecycle Structure

| Folder | Phase | Status |
|---|---|---|
| `00_Concept/` | Phase 0: Mission Brief, Constraints & Prototype BOM | Locked |
| `01_Analysis_and_Requirements/` | Phase 1A: SRS, Use Cases, Risk & Allocation Alignment | In Progress |
| `02_Architecture_and_Design/` | Phase 1B: 4-Layer Software, MQTT/IoT Schema, Serial ICD, UI & HW Partitioning | Planned |
| `03_Verification_and_Test_Plan/` | Phase 1C: Verification Matrix & Software-First Test Plan | Planned |
| `04_Firmware/` | Phase 2+: ESP32 Real-Time Control (`WROOM-32`) | Pending Design Lock |
| `05_Edge_Compute/` | Phase 2+: Pi 4 Edge AI (`YOLOv8n`) & Autonomy | Pending Design Lock |
| `06_Backend_and_MQTT/` | Phase 2+: Local Mosquitto Broker, FastAPI & SQLite | Pending Design Lock |
| `07_Frontend_React/` | Phase 2+: React Operator Dashboard | Pending Design Lock |

## Locked Stack Decisions
- **Comms / IoT:** Local `Mosquitto` **MQTT** broker (self-contained offline AP on Pi 4; QoS, LWT, Retain, Heartbeat).
- **Frontend:** **React** (Vite + Tailwind + MQTT-over-WebSockets).
- **Edge Compute:** Raspberry Pi 4 (2GB) + USB Webcam + `YOLOv8n` (ONNX/TFLite INT8).
- **Real-Time MCU:** ESP32 (`WROOM-32`) over framed USB-UART with CRC.
- **Approach:** Complete 100% of Analysis, Planning, and Design before implementation.
