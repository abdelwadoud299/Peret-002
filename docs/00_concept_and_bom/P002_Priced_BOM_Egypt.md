# PERET-002 (`P002`) — Egypt Priced BOM & Component Availability

**Currency:** EGP (Egyptian retail estimates from RAM Electronics, Makers Electronics, Micro Ohm, Electra, UGE, ElectroHub, Future Electronics)  
**Note:** Items marked **OWNED** are already on hand and excluded from the out-of-pocket cash total.

---

## 1. Out-of-Pocket Component Breakdown

| Subsystem | Component | Qty | Unit Est. (EGP) | Line Total (EGP) | Status / Notes |
|---|---|---:|---:|---:|---|
| **Compute** | Raspberry Pi 4 (2GB / 4GB) + Heatsink/Fan | 1 | 7,800 – 8,500 | ~8,000 | Placeholder SBC (4GB retail in Egypt) |
| | `ESP32` (38-pin `WROOM-32`) | 1 | 350 – 500 | **0 (OWNED)** | Already on hand |
| **Sensors** | `MPU6050` (GY-521 6-DOF IMU) | 1 | 120 – 175 | ~150 | I2C (`0x68`) |
| | `VL53L0X` ToF Distance Sensor | 4 | 395 – 450 | ~1,700 | `fl, fr, rl, rr` |
| | `TCA9548A` 1-to-8 I2C Multiplexer | 1 | 90 – 165 | ~130 | Isolates 4× `VL53L0X` |
| | USB Webcam (720p/1080p) | 1 | 350 – 600 | ~450 | Standard UVC |
| **Mobility** | `JGA25-370` Gearmotor w/ Encoder (100–200 RPM) | 6 | 175 – 375 | ~1,200 – 1,800 | Subtract owned motors from this line |
| | `BTS7960` 43A H-Bridge Motor Driver | 2 | 450 – 500 | ~950 | 1 per differential bank |
| | `Ø85 mm` Wheels + Shaft Couplers | 6 | 60 – 120 | ~500 | Match `4 mm` D-shaft |
| | Laser-cut `4 mm` Deck + 3D-Printed Arms | 1 | 400 – 700 | ~550 | Local laser/print service |
| **Payload** | Pan-Tilt Bracket + 2× `MG90S`/`SG90` + LED/Buzzer | 1 | 250 – 350 | ~300 | Replaces 5W laser |
| **Power** | `18650` Cells (3S Pack) | 3–6 | — | **0 (OWNED)** | Already on hand |
| | `3S` 20A–40A BMS + Charger | 1 | 150 – 350 | ~250 | 12.6V Li-ion charger |
| | Buck Converter (`LM2596` / `XL4015` 5V 3A+) | 2 | 60 – 100 | ~160 | Isolated Pi + ESP32/Servo rails |
| | E-Stop Switch + 12V Relay + Inline Fuse | 1 | 150 – 250 | ~200 | Hardware safety cutoff |

---

## 2. Budget Summary
- **Estimated Total (excluding owned ESP32 & 18650 cells):** **~14,340 – 15,240 EGP**
- **If Pi 4 (2GB) is sourced used/borrowed (~4,500–5,500 EGP) or substituted with a cheaper SBC:** **~11,000 – 12,000 EGP**
- **Cost-Cut Option if needed:** Replacing 4× `VL53L0X` + `TCA9548A` (~1,830 EGP) with 4× `HC-SR04` (~200 EGP total) saves **~1,600 EGP** immediately.
