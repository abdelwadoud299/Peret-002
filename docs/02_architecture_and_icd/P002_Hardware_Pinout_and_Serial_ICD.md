# PERET-002 (`P002`) — Hardware Pinout, Power Distribution & Serial ICD

**Phase:** 1B — Architecture & Design  
**MCU:** `ESP32 WROOM-32` (38-pin) · **Motor Drivers:** 2× `BTS7960` · **Distance:** 4× `VL53L0X` (`XSHUT`)

---

## 1. Power Distribution & Isolation

```text
[12V 3S 18650 Pack + BMS]
   ├──► [Fuse] ──► [Main Switch / Hardware E-Stop]
   │                  ├──► Left BTS7960 (B+/B-)
   │                  └──► Right BTS7960 (B+/B-)
   ├──► [Buck #1: 5V 3A+ Dedicated] ──► Raspberry Pi 4 (2GB) + USB Webcam
   └──► [Buck #2: 5V Isolated]      ──► ESP32 VIN (5V) + 2× SG90/MG90 Servos
```
> **Critical Rule:** Servos and motors **must never** share the Pi 4's 5V rail (Buck #1) to prevent brownouts/reboots during stall spikes.

---

## 2. ESP32 (`WROOM-32` 38-Pin) GPIO Allocation

All strapping pins (`GPIO0`, `GPIO2`, `GPIO12`, `GPIO15`) and flash pins (`GPIO6–11`) are avoided. Input-only pins (`GPIO34–39`) are assigned strictly to quadrature encoders.

| Subsystem | Signal | ESP32 GPIO | Direction | Notes |
|---|---|---|---|---|
| **Pi ↔ ESP32 UART** | `UART0 TX / RX` | `GPIO1 / GPIO3` | Bidir | USB-UART bridge (`921600` baud) |
| **Left `BTS7960`** | `RPWM / LPWM / EN` | `GPIO25 / GPIO26 / GPIO27` | Output | `R_EN` & `L_EN` tied to `GPIO27` |
| **Right `BTS7960`** | `RPWM / LPWM / EN` | `GPIO14 / GPIO13 / GPIO4` | Output | `R_EN` & `L_EN` tied to `GPIO4` |
| **Left Encoder** | `ENC_L_A / ENC_L_B` | `GPIO34 / GPIO35` | Input | Interrupt-capable, input-only |
| **Right Encoder** | `ENC_R_A / ENC_R_B` | `GPIO36 / GPIO39` | Input | Interrupt-capable, input-only |
| **I2C Bus (`MPU6050` + 4× `VL53L0X`)** | `SDA / SCL` | `GPIO21 / GPIO22` | Bidir | Shared bus; 400 kHz |
| **`VL53L0X` Addressing** | `XSHUT_FL / FR / RL / RR` | `GPIO16 / 17 / 18 / 19` | Output | Sequentially assign `0x30..0x33` at boot |
| **Pan-Tilt Gimbal** | `SERVO_PAN / SERVO_TILT` | `GPIO32 / GPIO33` | PWM | 50 Hz LEDC PWM |
| **Safe Payload** | `TARGET_LED / BUZZER` | `GPIO23 / GPIO5` | Output | Replaces 5W laser for indoor demo |

---

## 3. Pi ↔ ESP32 Serial ICD (`921600` baud, 50 Hz)

- **Framing:** Newline-delimited compact JSON (or binary frame) with `seq` (uint16) and `crc16` (`CRC-16/CCITT-FALSE`) to detect corruption.
- **Heartbeat / Watchdog:** Pi must send a `CMD` packet at ≥ 20 Hz (50 ms). If `ESP32` receives no valid `CMD` for **> 200 ms**, it immediately sets `EN=0`, `RPWM=LPWM=0`, and locks into `ESTOP_FAULT`.

### Pi → ESP32 (`CMD` Packet)
```json
{"seq":1024,"v":0.18,"omega":0.0,"pan":90,"tilt":90,"led":0,"buzz":0,"estop":0,"crc":"0x3B19"}
```

### ESP32 → Pi (`TEL` Packet, 20–50 Hz)
```json
{"seq":1024,"v_meas":0.178,"w_meas":0.01,"yaw":12.4,"pitch":1.0,"roll":0.4,"tof":[820,790,1200,1150],"fault":0,"crc":"0x6C9F"}
```
- **`fault` bitmask:** `0` = OK, `1` = Link-loss watchdog, `2` = Tilt >25°, `4` = Obstacle hard-stop, `8` = E-Stop active.
