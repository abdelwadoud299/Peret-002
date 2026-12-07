#pragma once
#include <cmath>
#include <cstdint>

namespace p002 {

constexpr uint8_t FAULT_NONE     = 0;
constexpr uint8_t FAULT_WATCHDOG = 1 << 0; // bit 0: >200 ms serial loss
constexpr uint8_t FAULT_TILT     = 1 << 1; // bit 1: >25 deg pitch/roll
constexpr uint8_t FAULT_OBSTACLE = 1 << 2; // bit 2: <200 mm hard-stop reflex
constexpr uint8_t FAULT_ESTOP    = 1 << 3; // bit 3: HW/UI E-Stop

struct SafetyLatch {
    uint32_t watchdog_timeout_ms = 200;
    float max_tilt_deg = 25.0f;
    int min_obstacle_mm = 200;

    uint32_t last_cmd_ms = 0;
    uint8_t fault_mask = FAULT_NONE;
    bool latched = false;

    void feed_watchdog(uint32_t now_ms) { last_cmd_ms = now_ms; }

    uint8_t update(uint32_t now_ms, float pitch_deg, float roll_deg, int front_min_mm,
                   bool hw_estop, bool ui_estop, bool reset_req) {
        if (now_ms - last_cmd_ms > watchdog_timeout_ms) {
            fault_mask |= FAULT_WATCHDOG;
            latched = true;
        }
        if (std::fabs(pitch_deg) > max_tilt_deg || std::fabs(roll_deg) > max_tilt_deg) {
            fault_mask |= FAULT_TILT;
            latched = true;
        }
        if (hw_estop || ui_estop) {
            fault_mask |= FAULT_ESTOP;
            latched = true;
        }
        if (front_min_mm > 0 && front_min_mm < min_obstacle_mm) {
            fault_mask |= FAULT_OBSTACLE;
        } else {
            fault_mask &= static_cast<uint8_t>(~FAULT_OBSTACLE);
        }

        if (reset_req && !hw_estop && !ui_estop &&
            std::fabs(pitch_deg) <= max_tilt_deg &&
            (now_ms - last_cmd_ms <= watchdog_timeout_ms)) {
            fault_mask &= FAULT_OBSTACLE;
            latched = false;
        }
        return fault_mask;
    }

    bool motors_allowed() const {
        return !latched && (fault_mask == FAULT_NONE);
    }
};

} // namespace p002
