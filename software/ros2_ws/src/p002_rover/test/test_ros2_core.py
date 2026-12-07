from p002_rover.crc16 import crc16_ccitt_false
from p002_rover.fsm_logic import MissionFsm


def test_crc16_matches_cpp_golden_vector():
    assert crc16_ccitt_false(b"123456789") == 0x29B1


def test_fsm_cooldown_and_return_to_previous_mode():
    fsm = MissionFsm(dwell_s=1.5, cooldown_s=5.0, teleop_timeout_s=0.5)
    fsm.request_mode("MANUAL_TELEOP")
    fsm.update_teleop(0.20, 0.0, now_s=10.0)

    # Detection triggers TARGET_INTERVENE
    out1 = fsm.step(10.1, hw_fault=0, patrol_v=0.2, patrol_omega=0.0, detection_conf=0.85, target_dx=0.2)
    assert out1.state == "TARGET_INTERVENE"
    assert out1.intervened is True
    assert out1.led == 1

    # After 1.5 s dwell, returns to MANUAL_TELEOP
    out2 = fsm.step(11.7, hw_fault=0, patrol_v=0.2, patrol_omega=0.0, detection_conf=0.90)
    assert out2.state == "MANUAL_TELEOP"

    # Cooldown (5 s) blocks immediate re-trigger on same target
    out3 = fsm.step(12.0, hw_fault=0, patrol_v=0.2, patrol_omega=0.0, detection_conf=0.95)
    assert out3.state == "MANUAL_TELEOP"


def test_teleop_timeout_and_estop_reset():
    fsm = MissionFsm(teleop_timeout_s=0.5)
    fsm.request_mode("MANUAL_TELEOP")
    fsm.update_teleop(0.22, 0.5, now_s=1.0)

    assert fsm.step(1.2, 0, 0.0, 0.0, 0.0).v == 0.22
    # Silent > 500 ms zeroes velocity
    assert fsm.step(1.6, 0, 0.0, 0.0, 0.0).v == 0.0

    # Fault latches ESTOP_FAULT; reset requires hw_fault == 0
    out_f = fsm.step(1.7, hw_fault=8, patrol_v=0.0, patrol_omega=0.0, detection_conf=0.0)
    assert out_f.state == "ESTOP_FAULT"
    assert fsm.reset_fault(hw_fault=8) is False
    assert fsm.reset_fault(hw_fault=0) is True
    assert fsm.state == "IDLE"
