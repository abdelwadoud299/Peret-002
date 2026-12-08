# PERET-002 (`P002`) — Egypt Priced BOM (Cairo Retail Estimate)

**Currency:** EGP (Egyptian retail estimates from RAM Electronics, Makers Electronics, Micro Ohm, Electra, UGE, ElectroHub, Future Electronics)

---

## 1. Component Breakdown

| Subsystem | Component | Qty | Unit Est. (EGP) | Line Total (EGP) | Notes |
|---|---|---:|---:|---:|---|
| **Compute & Vision** | Mid-Range Android Smartphone | 1 | 6,500 | 6,500 | Edge AI camera + ROS 2 / vision node |
| | `ESP32` (`WROOM-32` 38-pin) | 1 | 425 | 425 | Real-time MCU (`50 Hz` PID + safety) |
| **Sensors** | `HC-SR04` Ultrasonic Distance Sensor | 4 | 50 | 200 | `fl, fr, rl, rr` (`<200 mm` stop) |
| | `MPU6050` (GY-521 6-DOF IMU) | 1 | 150 | 150 | I2C (`0x68`) tilt cutoff (`>25°`) |
| **Mobility** | `JGA25-370` Gearmotor w/ Encoder (100–200 RPM) | 6 | 250 | 1,500 | 6WD rocker-bogie drive |
| | `BTS7960` 43A H-Bridge Motor Driver | 2 | 475 | 950 | 1 per differential bank |
| | `Ø85 mm` Wheels + Shaft Couplers | 6 | 83 | 500 | Match `4 mm` D-shaft |
| **Payload** | Pan-Tilt Bracket + 2× `SG90` + LED/Buzzer | 1 | 300 | 300 | 2-DOF targeting indicator |
| **Power & Safety** | `18650` Cells (`3S` Pack) | 3–6 | — | 600 | `11.1V` nominal main pack |
| | `3S` 20A–40A BMS + Charger | 1 | 250 | 250 | `12.6V` Li-ion charger |
| | Buck Converter (`5V / 3A` UBEC) | 1 | 80 | 80 | Regulated `5V` rail for ESP32 & servos |
| | E-Stop Switch + 12V Relay + Inline Fuse | 1 | 200 | 200 | Hardware safety cutoff |
| **Chassis & Fab** | Laser-Cut `3 mm` MDF/Acrylic + Phone Cradle + HW | 1 | 550 | 550 | Enclosure, linkages, `608ZZ`, `M8/M3` |

---

## 2. Total Cost Summary
- **Total Prototype BOM:** **`12,205 EGP`**
  - Compute & Vision: `6,925 EGP`
  - Mobility & Drivers: `2,950 EGP`
  - Power & Safety: `1,130 EGP`
  - Sensors & Payload: `650 EGP`
  - Chassis & Fabrication: `550 EGP`
