# PERET-002 (`P002`) — IoT/MQTT Schema, Offline Backend & React UI Spec

**Phase:** 1B — Architecture & Design (Patched)  
**Network:** Self-contained Pi 4 WPA2 Wi-Fi AP (`PERET-002-AP`, `192.168.4.1`) with authenticated `Mosquitto` broker.

---

## 1. MQTT Broker & Topic Schema (`Mosquitto`, Username/Password Auth)

- **Ports:** `1883` (TCP for Pi ROS 2 bridge) · `9001` (WebSockets for React browser client)
- **Last Will & Testament (LWT):** Rover bridge connects with LWT `peret002/status/availability` → `"offline"` (`QoS 1`, `retain=true`), and publishes `"online"` on connect.

| Topic | Direction | QoS | Retain | Rate | Payload Summary |
|---|---|---|---|---|---|
| `peret002/status/availability` | Rover → UI | `1` | `true` | On change / LWT | `"online"` \| `"offline"` |
| `peret002/state/shadow` | Rover → UI | `1` | `true` | On state change | `{"fsm":"AUTO_PATROL","fault":0,"target_led":false,"ts":...}` |
| `peret002/telemetry/motion` | Rover → UI | `0` | `false` | 10 Hz | `{"v":0.18,"omega":0.0,"yaw":12.4,"pitch":1.1,"roll":0.5}` |
| `peret002/telemetry/sensors` | Rover → UI | `0` | `false` | 10 Hz | `{"fl":820,"fr":790,"rl":1200,"rr":1150,"batt_v":11.8,"cpu_temp":54}` |
| `peret002/events/intervention` | Rover → UI | `1` | `false` | Event | `{"id":42,"class":"weed","conf":0.87,"pan":15,"tilt":-10,"ts":...}` |
| `peret002/cmd/teleop` | UI → Rover | `0` | `false` | 10–20 Hz | `{"v":0.20,"omega":-0.5}` *(Pi zeroes if silent >500 ms)* |
| `peret002/cmd/mode` | UI → Rover | `1` | `false` | Event | `{"mode":"IDLE\|MANUAL_TELEOP\|AUTO_PATROL","seq":104}` |
| `peret002/cmd/estop` | UI → Rover | `2` | `false` | Event | `{"estop":true,"seq":105}` |
| `peret002/cmd/reset` | UI → Rover | `2` | `false` | Event | `{"reset":true,"seq":106}` |

---

## 2. Offline Store-and-Forward (`FastAPI` + `SQLite` WAL Mode)

SQLite runs in **`PRAGMA journal_mode=WAL;`** on `/var/lib/peret002/p002.db` for safe concurrent reads/writes and reduced SD card wear.

### Core Tables
- **`interventions`**: `(id INTEGER PK, ts TEXT, class_name TEXT, confidence REAL, pan_deg REAL, tilt_deg REAL)`
- **`telemetry_snapshots`**: `(id INTEGER PK, ts TEXT, fsm_state TEXT, v REAL, omega REAL, yaw REAL, fl INTEGER, fr INTEGER, rl INTEGER, rr INTEGER, batt_v REAL)`
- **`fault_events`**: `(id INTEGER PK, ts TEXT, fault_code INTEGER, detail TEXT)`

### FastAPI Endpoints (`:8000`)
- `GET /api/health` — Pi RAM/CPU/temp + ROS 2 bridge status
- `GET /api/sync?after_int_id=0&after_tel_id=0&after_fault_id=0` — **Per-table cursor sync** returning missed rows across all 3 tables
- `GET /api/interventions` — Full session log + CSV/JSON export
- `GET /video_feed` — MJPEG stream fed directly from ROS 2 `/vision/annotated_frame`

---

## 3. React Operator Dashboard Spec (`software/frontend/`)

Built with **React + Vite + Tailwind CSS + `mqtt.js` (WebSockets)**:
1. **Top Status Bar:** LWT Availability Badge (`ONLINE`/`OFFLINE`), FSM State pill, `batt_v` gauge, `RESET FAULT` button (`QoS 2` → `peret002/cmd/reset`), and red **EMERGENCY STOP** (`QoS 2` → `peret002/cmd/estop`).
2. **Live Vision Feed (Left):** MJPEG stream from `/video_feed` with `YOLOv8n` bounding boxes + target crosshair.
3. **Control & Telemetry (Right):** Mode Switcher (`IDLE`, `MANUAL_TELEOP`, `AUTO_PATROL`), Virtual D-Pad / WASD teleop (transmitting at ≥10 Hz while held), 4× `VL53L0X` (`fl, fr, rl, rr`) bars, Speed (`v, ω`), and IMU Pitch/Roll/Yaw.
4. **Intervention & Fault Log (Bottom):** Auto-synced table populated via `/api/sync` per-table cursors + live `events/intervention` stream.
