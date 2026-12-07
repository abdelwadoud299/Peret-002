#pragma once
#include <algorithm>

namespace p002 {

struct PidController {
    float kp = 180.0f;
    float ki = 90.0f;
    float kd = 5.0f;
    float out_min = -255.0f;
    float out_max = 255.0f;

    float integral = 0.0f;
    float prev_error = 0.0f;

    void reset() {
        integral = 0.0f;
        prev_error = 0.0f;
    }

    float step(float setpoint, float measured, float dt) {
        if (dt <= 0.0f) return 0.0f;
        const float err = setpoint - measured;
        integral = std::clamp(integral + err * dt, -100.0f, 100.0f);
        const float deriv = (err - prev_error) / dt;
        prev_error = err;
        return std::clamp(kp * err + ki * integral + kd * deriv, out_min, out_max);
    }
};

} // namespace p002
