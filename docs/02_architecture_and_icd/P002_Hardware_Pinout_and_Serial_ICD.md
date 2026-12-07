# PERET-002 (`P002`) — Hardware Pinout, Power Distribution & Serial ICD

**Phase:** 1B — Architecture & Design (Patched)  
**MCU:** `ESP32 WROOM-32` (38-pin) · **Drivers:** 2× `BTS7960` · **Distance:** 4× `VL53L0X` via `TCA9548A`

---

## 1. Power Distribution & Isolation

```text
[12V 3S 18650 Pack + BMS]
   └──► [Main Fuse]
           ├──► [12V DC Relay / Rated E-Stop Switch] ──► Left & Right BTS7960 (B+/B-)
           ├──► [Buck #1: 5V 3A+ Dedicated] ──────────► Raspberry Pi 4 (2GB) + Webcam
           └──► [Buck #2: 5V Isolated] ───────────────► ESP32 VIN (5V) + 2× SG90/MG90 Servos
```
> **Critical Rules:**
> 1. **Main Fuse** protects both `BTS7960` drivers AND both buck converters.
> 2. **Data-Only USB Cable** (5V VBUS wire disconnected/taped) connects Pi 4 ↔ `ESP32` so Buck #2 remains the sole 5V source for the `ESP32`.
> 3. **3.3V Safety:** Quadrature encoder outputs (if 5V) must pass through a voltage divider / level shifter before `ESP32` GPIOs.

---

## 2. ESP32 (`WROOM-32` 38-Pin) GPIO Allocation

Strapping pins (`GPIO0`, `GPIO2`, `GPIO12`, `GPIO15`), flash pins (`GPIO6–11`), and boot-glitch pins (`GPIO14`, `GPIO5`) are avoided.

| Subsystem | Signal | ESP32 GPIO | Direction | Notes |
|---|---|---|---|---|
| **Pi ↔ ESP32 UART** | `UART0 TX / RX` | `GPIO1 / GPIO3` | Bidir | Data-only USB-UART (`921600` baud) |
| **Left `BTS7960`** | `RPWM / LPWM / EN` | `GPIO25 / GPIO26 / GPIO27` | Output | `R_EN` & `L_EN` tied to `GPIO27` |
| **Right `BTS7960`** | `RPWM / LPWM / EN` | `GPIO18 / GPIO13 / GPIO4` | Output | `GPIO18` replaces boot-glitch `GPIO14` |
| **Left Encoder** | `ENC_L_A / ENC_L_B` | `GPIO34 / GPIO35` | Input | Input-only; external `10kΩ` pull-ups to `3.3V` |
| **Right Encoder** | `ENC_R_A / ENC_R_B` | `GPIO16 / GPIO17` | Input | Interrupt-capable with pull-ups enabled |
| **I2C Bus (`MPU6050` + `TCA9548A`)** | `SDA / SCL` | `GPIO21 / GPIO22` | Bidir | `MPU6050` (`0x68`) + `TCA9548A` (`0x70`) → 4× `VL53L0X` |
| **Pan-Tilt Gimbal** | `SERVO_PAN / SERVO_TILT` | `GPIO32 / GPIO33` | PWM | 50 Hz LEDC PWM |
| **Safe Payload** | `TARGET_LED / BUZZER` | `GPIO23 / GPIO19` | Output | `GPIO19` replaces boot-glitch `GPIO5` |
| **Battery Voltage** | `BATT_ADC` | `GPIO36 (VP)` | Analog In | Resistor divider (`12.6V → ≤3.1V`) |
| **HW E-Stop Sense** | `ESTOP_SENSE` | `GPIO39 (VN)` | Input | External `10kΩ` pull-up; reads relay/switch state |

---

## 3. Pi ↔ ESP32 Serial ICD (`921600` baud, 50 Hz)

- **Framing (Locked):** Newline-delimited JSON with `seq` (`uint16`) and `crc` (`CRC-16/CCITT-FALSE` over payload).
- **Watchdog:** Pi's dedicated heartbeat thread sends `CMD` at ≥ 20 Hz. If `ESP32` receives no valid `CMD` for **> 200 ms**, it sets `EN=0`, `RPWM=LPWM=0`, and latches `ESTOP_FAULT`.

### Pi → ESP32 (`CMD` Packet)
```json
{"seq":1024,"v":0.18,"omega":0.0,"pan":90,"tilt":90,"led":0,"buzz":0,"estop":0,"reset":0,"crc":"0x3B19"}
```

### ESP32 → Pi (`TEL` Packet, 20–50 Hz)
```json
{"seq":1024,"v_meas":0.178,"w_meas":0.01,"yaw":12.4,"pitch":1.0,"roll":0.4,"fl":820,"fr":790,"rl":1200,"rr":1150,"batt_v":11.8,"fault":0,"crc":"0x6C9F"}
```
- **`fault` bitmask:** `0` = OK, `1` = Link-loss watchdog, `2` = Tilt >25°, `4` = Obstacle hard-stop (`<200 mm`), `8` = Hardware/UI E-Stop latched.
