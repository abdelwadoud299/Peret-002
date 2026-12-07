# PERET-002 (`P002`) — System & ROS 2 Humble Architecture

**Phase:** 1B — Architecture & Design (Patched)  
**Compute:** Raspberry Pi 4 (2GB, Ubuntu 22.04 Server Headless + `zram` + ROS 2 Humble) ↔ `ESP32 WROOM-32`  

---

## 1. End-to-End 4-Layer Architecture

```mermaid
flowchart TB
    subgraph L4["Layer 4: Operator Frontend (Laptop Browser)"]
        UI["React Dashboard (Vite + Tailwind)\nTeleop · Video · Gauges · Logs · E-Stop · Reset"]
    end

    subgraph L3["Layer 3: Offline Comms & Backend (Pi 4)"]
        AP["WPA2 Wi-Fi AP: PERET-002-AP"]
        MQTT["Mosquitto Broker (Auth)\nTCP :1883 | WS :9001"]
        API["FastAPI + SQLite (WAL)\nPer-Table Sync & MJPEG"]
    end

    subgraph L2["Layer 2: Edge Compute & Autonomy (Pi 4 / ROS 2 Humble)"]
        VISION["vision_yolo_node\nUSB Cam + YOLOv8n 320px ONNX"]
        FSM["mission_fsm_node\nSingle FSM Authority"]
        PATROL["patrol_nav_node\nToF Turnaround (<300mm)"]
        BRIDGE["esp32_bridge_node\nDedicated Heartbeat Thread"]
        IOT["mqtt_iot_bridge_node\nROS 2 ↔ MQTT + 500ms Teleop Timeout"]
    end

    subgraph L1["Layer 1: Real-Time Firmware (ESP32 WROOM-32)"]
        PID["Diff-Drive PID & Odometry"]
        SENS["4x VL53L0X (TCA9548A) + MPU6050"]
        ACT["2-DOF Pan-Tilt + LED/Buzzer"]
        WD["200ms Watchdog & Safety Latch"]
    end

    UI <-->|"MQTT-WS + HTTP"| AP
    AP <--> MQTT
    AP <--> API
    MQTT <--> IOT
    API <--> IOT
    VISION -->|"/vision/annotated_frame (JPEG)"| API
    IOT <--> FSM
    VISION --> FSM
    PATROL --> FSM
    FSM --> BRIDGE
    BRIDGE <-->|"Data-Only USB-UART 921600bps + CRC16"| WD
    WD <--> PID
    WD <--> SENS
    WD <--> ACT
```

---

## 2. ROS 2 Humble Node Graph & Key Rules

| Node | Subscribes | Publishes | Rate | Purpose |
|---|---|---|---|---|
| `esp32_bridge_node` | `/cmd_vel`, `/gimbal_cmd`, `/safety/reset_req`, `/system/estop` | `/odom`, `/imu/data`, `/range/fl,fr,rl,rr`, `/safety/state` | 20–50 Hz | Framed serial I/O; **dedicated high-priority heartbeat thread** so `YOLOv8n` CPU spikes never starve the 200 ms watchdog |
| `vision_yolo_node` | USB Webcam (`/dev/video0`) | `/vision/detections`, `/vision/annotated_frame` (`CompressedImage`) | ≥ 5 Hz | `YOLOv8n` `320×320` **ONNX Runtime INT8** (CNN feature extraction → localization for chlorosis/necrosis/weeds); FastAPI subscribes to `/vision/annotated_frame` for `/video_feed` |
| `patrol_nav_node` | `/range/fl,fr`, `/odom`, `/fsm/state` | `/patrol/cmd_vel` | 20 Hz | Cruises at `0.20 m/s`; commands 180° turnaround when `fl`/`fr` `< 300 mm` |
| `mission_fsm_node` | `/vision/detections`, `/patrol/cmd_vel`, `/teleop/cmd_vel`, `/safety/state`, `/fsm/mode_req`, `/safety/reset_req` | `/cmd_vel`, `/gimbal_cmd`, `/fsm/state`, `/interventions/event` | 20 Hz | **Single FSM authority**; enforces 5 s target cooldown after `TARGET_INTERVENE` |
| `mqtt_iot_bridge_node` | `/odom`, `/imu/data`, `/range/*`, `/fsm/state`, `/interventions/event`, `/safety/state` | `/teleop/cmd_vel`, `/fsm/mode_req`, `/system/estop`, `/safety/reset_req` | Event / 10 Hz | Bridges ROS 2 ↔ Mosquitto; enforces **500 ms UI teleop timeout**; writes SQLite WAL |

---

## 3. Single-Authority 5-State Mission FSM (`mission_fsm_node`)

`ESP32` maintains only a hardware safety latch (`ARMED` vs `ESTOP_FAULT`). All mission states live on the Pi:

```mermaid
stateDiagram-v2
    [*] --> IDLE : Boot / Safe Init
    IDLE --> MANUAL_TELEOP : UI Mode = MANUAL
    IDLE --> AUTO_PATROL : UI Mode = AUTO
    MANUAL_TELEOP --> IDLE : UI Mode = IDLE
    AUTO_PATROL --> IDLE : UI Mode = IDLE
    AUTO_PATROL --> TARGET_INTERVENE : Detection >= 0.55 (Cooldown Clear)
    MANUAL_TELEOP --> TARGET_INTERVENE : Assist Detection >= 0.55 (Cooldown Clear)
    TARGET_INTERVENE --> AUTO_PATROL : Dwell Done + 5s Cooldown (if prev=AUTO)
    TARGET_INTERVENE --> MANUAL_TELEOP : Dwell Done + 5s Cooldown (if prev=MANUAL)
    IDLE --> ESTOP_FAULT : E-Stop / Watchdog >200ms
    MANUAL_TELEOP --> ESTOP_FAULT : E-Stop / Tilt >25deg / Watchdog
    AUTO_PATROL --> ESTOP_FAULT : E-Stop / Tilt >25deg / Watchdog
    TARGET_INTERVENE --> ESTOP_FAULT : E-Stop / Tilt >25deg / Watchdog
    ESTOP_FAULT --> IDLE : Explicit RESET_FAULT (HW Fault Cleared)
```
