# PERET-002 (`P002`) — IoT/MQTT Schema, Offline Backend & React UI Spec

**Phase:** 1B — Architecture & Design  
**Network:** Self-contained Pi 4 Wi-Fi AP (`PERET-002-AP`, `192.168.4.1`) — zero internet/campus Wi-Fi dependency.

---

## 1. MQTT Broker & Topic Schema (`Mosquitto`)

- **Ports:** `1883` (TCP for Pi ROS 2 bridge) · `9001` (WebSockets for React browser client)
- **Last Will & Testament (LWT):** Rover bridge connects with LWT topic `peret002/status/availability`, payload `"offline"`, `QoS 1`, `retain=true`. On connect, publishes `"online"` (`retain=true`).

| Topic | Direction | QoS | Retain | Rate | Payload Summary |
|---|---|---|---|---|---|
| `peret002/status/availability` | Rover → UI | `1` | `true` | On change / LWT | `"online"` \| `"offline"` |
| `peret002/state/shadow` | Rover → UI | `1` | `true` | On state change | `{"fsm":"AUTO_PATROL","estop":false,"target_led":false,"ts":...}` |
| `peret002/telemetry/motion` | Rover → UI | `0` | `false` | 10 Hz | `{"v":0.18,"omega":0.0,"yaw":12.4,"pitch":1.1,"roll":0.5}` |
| `peret002/telemetry/sensors` | Rover → UI | `0` | `false` | 10 Hz | `{"tof_mm":[820,790,1200,1150],"batt_v":11.8,"cpu_temp":54}` |
| `peret002/events/intervention` | Rover → UI | `1` | `false` | Event | `{"id":42,"class":"weed","conf":0.87,"pan":15,"tilt":-10,"ts":...}` |
| `peret002/cmd/teleop` | UI → Rover | `0` | `false` | 10–20 Hz | `{"v":0.20,"omega":-0.5}` |
| `peret002/cmd/mode` | UI → Rover | `1` | `false` | Event | `{"mode":"IDLE\|MANUAL_TELEOP\|AUTO_PATROL","seq":104}` |
| `peret002/cmd/estop` | UI → Rover | `2` | `false` | Event | `{"estop":true,"seq":105}` |

---

## 2. Offline Store-and-Forward (`FastAPI` + `SQLite`)

To guarantee zero data loss when the laptop disconnects in dead university halls:
1. `mqtt_iot_bridge_node` writes every `events/intervention` and 1 Hz `telemetry_snapshots` row directly into local SQLite (`/var/lib/peret002/p002.db`) with an auto-incrementing `id` and `synced` timestamp.
2. When the React dashboard reconnects, it queries `GET /api/sync?after_id=<last_seen_id>` to backfill all missed detections and telemetry.

### Core SQLite Tables
- **`interventions`**: `(id INTEGER PK, ts TEXT, class_name TEXT, confidence REAL, pan_deg REAL, tilt_deg REAL, x_est REAL, y_est REAL)`
- **`telemetry_snapshots`**: `(id INTEGER PK, ts TEXT, fsm_state TEXT, v REAL, omega REAL, yaw REAL, tof_fl INTEGER, tof_fr INTEGER, batt_v REAL)`
- **`fault_events`**: `(id INTEGER PK, ts TEXT, fault_code TEXT, detail TEXT)`

### FastAPI Endpoints (`:8000`)
- `GET /api/health` — Pi RAM/CPU/disk + ROS 2 bridge status
- `GET /api/sync?after_id=0` — Missed interventions & telemetry for Store-and-Forward
- `GET /api/interventions` — Full session log + CSV/JSON export for defense demo
- `GET /video_feed` — MJPEG stream of USB webcam with `YOLOv8n` bounding boxes

---

## 3. React Operator Dashboard Spec (`software/frontend/`)

Built with **React + Vite + Tailwind CSS + `mqtt.js` (WebSockets)** with 4 primary panels:
1. **Top Status Bar:** LWT Availability Badge (`ONLINE`/`OFFLINE`), Active FSM State pill, Battery Voltage, and oversized red **EMERGENCY STOP** button (`QoS 2`).
2. **Live Vision Feed (Left):** MJPEG stream from `/video_feed` showing live `YOLOv8n` bounding boxes + target crosshair.
3. **Control & Telemetry (Right):**
   - Mode Switcher (`IDLE`, `MANUAL_TELEOP`, `AUTO_PATROL`, `RESET FAULT`)
   - Virtual D-Pad / WASD keyboard teleop + Pan-Tilt manual sliders
   - Live 4× `VL53L0X` ToF bar indicators + Speed (`v, ω`) + IMU Pitch/Roll/Yaw
4. **Intervention & Store-and-Forward Log (Bottom):** Auto-synced table of detected targets (timestamp, class, confidence, gimbal angle) with offline-sync indicator.
