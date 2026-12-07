#include <cassert>
#include <cstring>
#include <iostream>

#include "../include/crc16.h"
#include "../include/pid.h"
#include "../include/safety.h"

int main() {
    // TEST-14: CRC-16/CCITT-FALSE golden vector
    const char* vec = "123456789";
    uint16_t crc = p002::crc16_ccitt_false(reinterpret_cast<const uint8_t*>(vec), std::strlen(vec));
    assert(crc == 0x29B1);

    // TEST-03: PID step response drives positive output toward setpoint
    p002::PidController pid;
    float out = pid.step(0.20f, 0.0f, 0.02f);
    assert(out > 0.0f && out <= 255.0f);

    // TEST-01: 200 ms watchdog latches FAULT_WATCHDOG and blocks motors
    p002::SafetyLatch safety;
    safety.feed_watchdog(1000);
    assert(safety.update(1150, 0.0f, 0.0f, 800, false, false, false) == p002::FAULT_NONE);
    assert(safety.motors_allowed());
    assert((safety.update(1250, 0.0f, 0.0f, 800, false, false, false) & p002::FAULT_WATCHDOG) != 0);
    assert(!safety.motors_allowed());

    // TEST-12: RESET_FAULT clears latch once watchdog is fed again
    safety.feed_watchdog(1260);
    assert(safety.update(1270, 0.0f, 0.0f, 800, false, false, true) == p002::FAULT_NONE);
    assert(safety.motors_allowed());

    // TEST-11: Tilt > 25 deg latches FAULT_TILT
    assert((safety.update(1280, 26.5f, 0.0f, 800, false, false, false) & p002::FAULT_TILT) != 0);
    assert(!safety.motors_allowed());

    std::cout << "All P002 firmware host tests PASSED (TEST-01, TEST-03, TEST-11, TEST-12, TEST-14)\n";
    return 0;
}
