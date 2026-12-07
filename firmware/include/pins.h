#pragma once

// PERET-002 (P002) ESP32 WROOM-32 (38-pin) GPIO Allocation
// Avoids strapping pins (0, 2, 12, 15), flash pins (6-11), and boot-glitch pins (14, 5).

// Left BTS7960 Motor Driver
constexpr int PIN_L_RPWM = 25;
constexpr int PIN_L_LPWM = 26;
constexpr int PIN_L_EN   = 27;

// Right BTS7960 Motor Driver
constexpr int PIN_R_RPWM = 18;
constexpr int PIN_R_LPWM = 13;
constexpr int PIN_R_EN   = 4;

// Quadrature Encoders (3.3V-safe / level-shifted)
constexpr int PIN_ENC_L_A = 34; // Input-only, external 10k pull-up
constexpr int PIN_ENC_L_B = 35; // Input-only, external 10k pull-up
constexpr int PIN_ENC_R_A = 16;
constexpr int PIN_ENC_R_B = 17;

// Shared I2C Bus (MPU6050 @ 0x68 + TCA9548A @ 0x70 -> 4x VL53L0X)
constexpr int PIN_I2C_SDA = 21;
constexpr int PIN_I2C_SCL = 22;

// 2-DOF Pan-Tilt Gimbal & Safe Payload
constexpr int PIN_SERVO_PAN  = 32;
constexpr int PIN_SERVO_TILT = 33;
constexpr int PIN_TARGET_LED = 23;
constexpr int PIN_BUZZER     = 19;

// Battery ADC & Hardware E-Stop Sense
constexpr int PIN_BATT_ADC    = 36; // VP: 12.6V -> <=3.1V divider
constexpr int PIN_ESTOP_SENSE = 39; // VN: external 10k pull-up
