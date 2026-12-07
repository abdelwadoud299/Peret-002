# PERET-002 (`P002`) — Bench Wiring & Power Guide

**Phase:** `G3` — Hardware & Pi 4 Setup Reference

---

## 1. Power & Safety Wiring Checklist
1. **12V 3S 18650 Pack + BMS** → **Main Inline Fuse (15A–20A)** *before* any branch split.
2. **Branch A (Motor Rail):** Main Fuse → **12V DC-Rated E-Stop Switch / Automotive Relay** → Left & Right `BTS7960` (`B+`/`B-`).
   - Wire `GPIO39 (ESTOP_SENSE)` with a `10kΩ` pull-up to `3.3V` and relay sense contact to `GND` (`LOW` = E-Stop active).
3. **Branch B (Pi Rail):** Main Fuse → **Buck #1 (`5V 3A+`)** → Raspberry Pi 4 (2GB) + Heatsink/Fan + USB Webcam.
4. **Branch C (MCU & Servo Rail):** Main Fuse → **Buck #2 (`5V`)** → `ESP32 VIN (5V)` + `SG90/MG90` Pan/Tilt Servos.
5. **Data-Only USB Cable (Pi ↔ ESP32):** Tape/disconnect the red `+5V` VBUS wire inside the USB cable (keep `D+`, `D-`, `GND`) so the Pi USB port never back-powers Buck #2.

---

## 2. Analog & Level-Shifting Details
- **Battery Voltage Divider (`GPIO36 / VP`):**
  - `R1 = 30kΩ` (from `+12V` post-fuse) to `GPIO36`, `R2 = 10kΩ` (`GPIO36` to `GND`).
  - Ratio `= 10 / (30 + 10) = 0.25` → at `12.6V` max, `V_adc = 3.15V` (safe for 3.3V ESP32 ADC).
- **Quadrature Encoders (`GPIO34/35` & `16/17`):**
  - If encoder Hall sensors are `5V` push-pull, use `1kΩ / 2kΩ` voltage dividers (`5V → 3.33V`).
  - `GPIO34` & `GPIO35` are input-only with **no internal pull-ups** — add external `10kΩ` pull-ups to `3.3V`.

---

## 3. `TCA9548A` I2C Multiplexer Channel Map (`0x70`)
- `CH0` → `VL53L0X` Front-Left (`fl`)
- `CH1` → `VL53L0X` Front-Right (`fr`)
- `CH2` → `VL53L0X` Rear-Left (`rl`)
- `CH3` → `VL53L0X` Rear-Right (`rr`)
- `MPU6050` (`0x68`) sits directly on the shared `GPIO21 (SDA)` / `GPIO22 (SCL)` bus.

---

## 4. Raspberry Pi 4 (2GB) OS Prep
- **OS:** Ubuntu 22.04 Server (64-bit, **headless**, no desktop GUI) + **ROS 2 Humble**.
- **Memory:** Enable `zram-config` (compressed RAM swap) instead of SD-card swap.
- **Offline AP:** Configure `hostapd` + `dnsmasq` for WPA2 hotspot `PERET-002-AP` (`192.168.4.1/24`).
