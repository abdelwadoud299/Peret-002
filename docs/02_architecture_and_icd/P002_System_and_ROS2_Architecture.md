# PERET-002 (`P002`) — System & ROS 2 Humble Architecture

**Phase:** 1B — Architecture & Design  
**Compute:** Raspberry Pi 4 (2GB, Ubuntu 22.04 Server Headless + 2 GB Swap + ROS 2 Humble) ↔ `ESP32 WROOM-32`  

---

## 1. End-to-End 4-Layer Architecture

```mermaid
flowchart TB
    subgraph L4["Layer 4: Operator Frontend (Laptop Browser)"]
        UI["React Dashboard (Vite + Tailwind)\nTeleop · Video · Gauges · Logs · E-Stop"]
    end

    subgraph L3["Layer 3: Offline Comms & Backend (Pi 4)"]
        AP["Wi-Fi AP: PERET-002-AP"]
        MQTT["Mosquitto Broker\nTCP :1883 | WS :9001"]
        API["FastAPI + SQLite\nStore-and-Forward & MJPEG"]
    end

    subgraph L2["Layer 2: Edge Compute & Autonomy (Pi 4 / ROS 2 Humble)"]
        VISION["vision_yolo_node\nUSB Cam + YOLOv8n INT8"]
        FSM["mission_fsm_node\n5-State Controller"]
        PATROL["patrol_nav_node\nObstacle Turnaround"]
        BRIDGE["esp32_bridge_node\nSerial ↔ ROS 2"]
        IOT["mqtt_iot_bridge_node\nROS 2 ↔ MQTT"]
    end

    subgraph L1["Layer 1: Real-Time Firmware (ESP32 WROOM-32)"]
        PID["Diff-Drive PID & Odometry"]
        SENS["4x VL53L0X + MPU6050"]
        ACT["2-DOF Pan-Tilt + LED/Buzzer"]
        WD["200ms Watchdog & E-Stop"]
    end

    UI <-->|"MQTT-WS + HTTP"| AP
    AP <--> MQTT
    AP <--> API
    MQTT <--> IOT
    API <--> IOT
    IOT <--> FSM
    VISION --> FSM
    PATROL --> FSM
    FSM --> BRIDGE
    BRIDGE <-->|"USB-UART 921600bps + CRC16"| WD
    WD <--> PID
    WD <--> SENS
    WD <--> ACT
```

---

## 2. ROS 2 Humble Node Graph & Topics

| Node | Subscribes | Publishes | Rate | Purpose |
|---|---|---|---|---|
| `esp32_bridge_node` | `/cmd_vel` (`Twist`), `/gimbal_cmd` (`Vector3`), `/system/estop` (`Bool`) | `/odom` (`Odometry`), `/imu/data` (`Imu`), `/range/fl,fr,rl,rr` (`Range`), `/safety/state` (`String`) | 20–50 Hz | Framed serial I/O with ESP32; heartbeat & CRC verification |
| `vision_yolo_node` | USB Webcam (`/dev/video0`) | `/vision/detections` (`Detection2DArray` / custom JSON), `/vision/annotated_frame` | 5–10 Hz | `YOLOv8n` INT8 (ONNX/TFLite) inference; normalized target offset `(dx, dy)` |
| `patrol_nav_node` | `/range/*`, `/odom`, `/fsm/state` | `/patrol/cmd_vel` (`Twist`) | 20 Hz | Forward cruise; stops and executes 180°/clear-path turnaround on obstacle |
| `mission_fsm_node` | `/vision/detections`, `/patrol/cmd_vel`, `/teleop/cmd_vel`, `/safety/state`, `/fsm/mode_req` | `/cmd_vel` (`Twist`), `/gimbal_cmd`, `/fsm/state`, `/interventions/event` | 20 Hz | Arbitrates `IDLE`, `MANUAL_TELEOP`, `AUTO_PATROL`, `TARGET_INTERVENE`, `ESTOP_FAULT` |
| `mqtt_iot_bridge_node` | `/odom`, `/imu/data`, `/range/*`, `/fsm/state`, `/interventions/event` | `/teleop/cmd_vel`, `/fsm/mode_req`, `/system/estop` | Event / 10 Hz | Bridges ROS 2 to local Mosquitto MQTT + SQLite Store-and-Forward |

---

## 3. 5-State Mission FSM

```mermaid
stateDiagram-v2
    [*] --> IDLE : Boot / Safe Init
    IDLE --> MANUAL_TELEOP : UI Mode = MANUAL
    IDLE --> AUTO_PATROL : UI Mode = AUTO
    MANUAL_TELEOP --> IDLE : UI Mode = IDLE
    AUTO_PATROL --> IDLE : UI Mode = IDLE
    AUTO_PATROL --> TARGET_INTERVENE : YOLOv8n Detection >= Threshold
    TARGET_INTERVENE --> AUTO_PATROL : Aim + LED/Buzzer Dwell Done + Logged
    MANUAL_TELEOP --> TARGET_INTERVENE : Optional Assist Trigger
    IDLE --> ESTOP_FAULT : HW/UI E-Stop or Watchdog >200ms
    MANUAL_TELEOP --> ESTOP_FAULT : HW/UI E-Stop or Tilt >25deg or Watchdog
    AUTO_PATROL --> ESTOP_FAULT : HW/UI E-Stop or Tilt >25deg or Watchdog
    TARGET_INTERVENE --> ESTOP_FAULT : HW/UI E-Stop or Tilt >25deg or Watchdog
    ESTOP_FAULT --> IDLE : Explicit Operator Reset (Fault Cleared)
```
