#include <Arduino.h>
#include <ArduinoJson.h>
#include <ESP32Servo.h>
#include <Wire.h>
#include <Adafruit_VL53L0X.h>

#include "crc16.h"
#include "pid.h"
#include "pins.h"
#include "safety.h"

namespace {
constexpr float WHEEL_BASE_M = 0.34f;
constexpr float WHEEL_RADIUS_M = 0.0425f;
constexpr int TICKS_PER_REV = 440;
constexpr uint8_t TCA_ADDR = 0x70;
constexpr uint8_t MPU_ADDR = 0x68;

volatile long enc_l_ticks = 0;
volatile long enc_r_ticks = 0;

void IRAM_ATTR isr_enc_l() {
    enc_l_ticks += (digitalRead(PIN_ENC_L_B) == HIGH) ? 1 : -1;
}
void IRAM_ATTR isr_enc_r() {
    enc_r_ticks += (digitalRead(PIN_ENC_R_B) == HIGH) ? 1 : -1;
}

p002::PidController pid_l, pid_r;
p002::SafetyLatch safety;
Servo servo_pan, servo_tilt;
Adafruit_VL53L0X tof;

float target_v = 0.0f;
float target_w = 0.0f;
uint16_t last_seq = 0;
uint32_t last_loop_ms = 0;

void tca_select(uint8_t ch) {
    Wire.beginTransmission(TCA_ADDR);
    Wire.write(1 << ch);
    Wire.endTransmission();
}

void drive_bts7960(int rpwm_pin, int lpwm_pin, int en_pin, float pwm, bool enabled) {
    digitalWrite(en_pin, enabled ? HIGH : LOW);
    if (!enabled) {
        analogWrite(rpwm_pin, 0);
        analogWrite(lpwm_pin, 0);
        return;
    }
    int mag = static_cast<int>(constrain(fabsf(pwm), 0.0f, 255.0f));
    if (pwm >= 0.0f) {
        analogWrite(rpwm_pin, mag);
        analogWrite(lpwm_pin, 0);
    } else {
        analogWrite(rpwm_pin, 0);
        analogWrite(lpwm_pin, mag);
    }
}

bool read_mpu_tilt(float& pitch_deg, float& roll_deg) {
    Wire.beginTransmission(MPU_ADDR);
    Wire.write(0x3B);
    if (Wire.endTransmission(false) != 0) return false;
    if (Wire.requestFrom(MPU_ADDR, static_cast<uint8_t>(6)) != 6) return false;
    int16_t ax = (Wire.read() << 8) | Wire.read();
    int16_t ay = (Wire.read() << 8) | Wire.read();
    int16_t az = (Wire.read() << 8) | Wire.read();
    roll_deg = atan2f(static_cast<float>(ay), static_cast<float>(az)) * 57.2958f;
    pitch_deg = atan2f(static_cast<float>(-ax), sqrtf(static_cast<float>(ay * ay + az * az))) * 57.2958f;
    return true;
}
} // namespace

void setup() {
    Serial.begin(921600);
    Wire.begin(PIN_I2C_SDA, PIN_I2C_SCL, 400000);

    pinMode(PIN_L_RPWM, OUTPUT); pinMode(PIN_L_LPWM, OUTPUT); pinMode(PIN_L_EN, OUTPUT);
    pinMode(PIN_R_RPWM, OUTPUT); pinMode(PIN_R_LPWM, OUTPUT); pinMode(PIN_R_EN, OUTPUT);
    pinMode(PIN_TARGET_LED, OUTPUT); pinMode(PIN_BUZZER, OUTPUT);
    pinMode(PIN_ESTOP_SENSE, INPUT);
    pinMode(PIN_ENC_L_A, INPUT); pinMode(PIN_ENC_L_B, INPUT);
    pinMode(PIN_ENC_R_A, INPUT_PULLUP); pinMode(PIN_ENC_R_B, INPUT_PULLUP);

    attachInterrupt(digitalPinToInterrupt(PIN_ENC_L_A), isr_enc_l, RISING);
    attachInterrupt(digitalPinToInterrupt(PIN_ENC_R_A), isr_enc_r, RISING);

    servo_pan.attach(PIN_SERVO_PAN);
    servo_tilt.attach(PIN_SERVO_TILT);
    servo_pan.write(90);
    servo_tilt.write(90);

    // Wake MPU6050
    Wire.beginTransmission(MPU_ADDR);
    Wire.write(0x6B);
    Wire.write(0x00);
    Wire.endTransmission();

    for (uint8_t ch = 0; ch < 4; ++ch) {
        tca_select(ch);
        tof.begin();
    }

    last_loop_ms = millis();
    safety.feed_watchdog(last_loop_ms);
}

void loop() {
    static String rx_line;
    bool ui_estop = false;
    bool reset_req = false;

    while (Serial.available()) {
        char c = static_cast<char>(Serial.read());
        if (c == '\n') {
            JsonDocument doc;
            if (deserializeJson(doc, rx_line) == DeserializationError::Ok) {
                const char* crc_hex = doc["crc"] | "";
                uint16_t rx_crc = static_cast<uint16_t>(strtoul(crc_hex, nullptr, 16));
                doc.remove("crc");
                String canonical;
                serializeJson(doc, canonical);
                uint16_t calc = p002::crc16_ccitt_false(
                    reinterpret_cast<const uint8_t*>(canonical.c_str()), canonical.length());

                if (calc == rx_crc) {
                    safety.feed_watchdog(millis());
                    last_seq = doc["seq"] | last_seq;
                    target_v = doc["v"] | 0.0f;
                    target_w = doc["omega"] | 0.0f;
                    servo_pan.write(constrain(doc["pan"] | 90, 20, 160));
                    servo_tilt.write(constrain(doc["tilt"] | 90, 30, 150));
                    digitalWrite(PIN_TARGET_LED, (doc["led"] | 0) ? HIGH : LOW);
                    digitalWrite(PIN_BUZZER, (doc["buzz"] | 0) ? HIGH : LOW);
                    ui_estop = (doc["estop"] | 0) != 0;
                    reset_req = (doc["reset"] | 0) != 0;
                }
            }
            rx_line = "";
        } else if (rx_line.length() < 256) {
            rx_line += c;
        }
    }

    uint32_t now_ms = millis();
    if (now_ms - last_loop_ms < 20) return; // 50 Hz deterministic loop
    float dt = (now_ms - last_loop_ms) / 1000.0f;
    last_loop_ms = now_ms;

    long dl = enc_l_ticks; enc_l_ticks = 0;
    long dr = enc_r_ticks; enc_r_ticks = 0;
    float vl_meas = (static_cast<float>(dl) / TICKS_PER_REV) * (2.0f * PI * WHEEL_RADIUS_M) / dt;
    float vr_meas = (static_cast<float>(dr) / TICKS_PER_REV) * (2.0f * PI * WHEEL_RADIUS_M) / dt;

    int tof_mm[4] = {1500, 1500, 1500, 1500};
    for (uint8_t ch = 0; ch < 4; ++ch) {
        tca_select(ch);
        VL53L0X_RangingMeasurementData_t m;
        tof.rangingTest(&m, false);
        if (m.RangeStatus != 4) tof_mm[ch] = m.RangeMilliMeter;
    }

    float pitch = 0.0f, roll = 0.0f;
    read_mpu_tilt(pitch, roll);
    bool hw_estop = (digitalRead(PIN_ESTOP_SENSE) == LOW);
    int front_min = min(tof_mm[0], tof_mm[1]);
    uint8_t fault = safety.update(now_ms, pitch, roll, front_min, hw_estop, ui_estop, reset_req);

    float vl_sp = target_v - (target_w * WHEEL_BASE_M * 0.5f);
    float vr_sp = target_v + (target_w * WHEEL_BASE_M * 0.5f);

    if (safety.motors_allowed()) {
        drive_bts7960(PIN_L_RPWM, PIN_L_LPWM, PIN_L_EN, pid_l.step(vl_sp, vl_meas, dt), true);
        drive_bts7960(PIN_R_RPWM, PIN_R_LPWM, PIN_R_EN, pid_r.step(vr_sp, vr_meas, dt), true);
    } else {
        pid_l.reset();
        pid_r.reset();
        drive_bts7960(PIN_L_RPWM, PIN_L_LPWM, PIN_L_EN, 0.0f, false);
        drive_bts7960(PIN_R_RPWM, PIN_R_LPWM, PIN_R_EN, 0.0f, false);
    }

    float batt_v = (analogRead(PIN_BATT_ADC) / 4095.0f) * 3.3f * 4.06f; // 12.6V divider

    JsonDocument tel;
    tel["seq"] = last_seq;
    tel["v_meas"] = (vl_meas + vr_meas) * 0.5f;
    tel["w_meas"] = (vr_meas - vl_meas) / WHEEL_BASE_M;
    tel["pitch"] = pitch;
    tel["roll"] = roll;
    tel["fl"] = tof_mm[0]; tel["fr"] = tof_mm[1];
    tel["rl"] = tof_mm[2]; tel["rr"] = tof_mm[3];
    tel["batt_v"] = batt_v;
    tel["fault"] = fault;

    String body;
    serializeJson(tel, body);
    uint16_t crc = p002::crc16_ccitt_false(reinterpret_cast<const uint8_t*>(body.c_str()), body.length());
    char crc_buf[7];
    snprintf(crc_buf, sizeof(crc_buf), "0x%04X", crc);
    tel["crc"] = crc_buf;
    serializeJson(tel, Serial);
    Serial.println();
}
