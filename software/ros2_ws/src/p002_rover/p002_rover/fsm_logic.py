"""Single-authority 5-state Mission FSM for PERET-002 (pure Python, unit-testable)."""

from dataclasses import dataclass


@dataclass
class FsmOutput:
    state: str
    v: float
    omega: float
    pan: float
    tilt: float
    led: int
    buzz: int
    estop: int
    reset: int
    intervened: bool = False


class MissionFsm:
    VALID_MODES = ("IDLE", "MANUAL_TELEOP", "AUTO_PATROL")

    def __init__(self, dwell_s: float = 1.5, cooldown_s: float = 5.0, teleop_timeout_s: float = 0.5) -> None:
        self.state = "IDLE"
        self.prev_active_mode = "IDLE"
        self.dwell_s = dwell_s
        self.cooldown_s = cooldown_s
        self.teleop_timeout_s = teleop_timeout_s

        self._intervene_until = 0.0
        self._cooldown_until = 0.0
        self._last_teleop_ts = 0.0
        self._teleop_v = 0.0
        self._teleop_omega = 0.0
        self._target_pan = 90.0
        self._target_tilt = 90.0

    def request_mode(self, mode: str) -> None:
        if self.state == "ESTOP_FAULT" or mode not in self.VALID_MODES:
            return
        self.state = mode
        if mode in ("MANUAL_TELEOP", "AUTO_PATROL"):
            self.prev_active_mode = mode

    def update_teleop(self, v: float, omega: float, now_s: float) -> None:
        self._teleop_v = v
        self._teleop_omega = omega
        self._last_teleop_ts = now_s

    def trigger_estop(self) -> None:
        self.state = "ESTOP_FAULT"

    def reset_fault(self, hw_fault: int) -> bool:
        if self.state == "ESTOP_FAULT" and hw_fault == 0:
            self.state = "IDLE"
            self.prev_active_mode = "IDLE"
            return True
        return False

    def step(
        self,
        now_s: float,
        hw_fault: int,
        patrol_v: float,
        patrol_omega: float,
        detection_conf: float,
        target_dx: float = 0.0,
        target_dy: float = 0.0,
        conf_threshold: float = 0.55,
    ) -> FsmOutput:
        if hw_fault != 0:
            self.state = "ESTOP_FAULT"

        if self.state == "ESTOP_FAULT":
            return FsmOutput("ESTOP_FAULT", 0.0, 0.0, 90.0, 90.0, 0, 0, 1, 0)

        intervened = False
        if (
            self.state in ("AUTO_PATROL", "MANUAL_TELEOP")
            and detection_conf >= conf_threshold
            and now_s >= self._cooldown_until
        ):
            self.prev_active_mode = self.state
            self.state = "TARGET_INTERVENE"
            self._intervene_until = now_s + self.dwell_s
            self._cooldown_until = self._intervene_until + self.cooldown_s
            self._target_pan = max(20.0, min(160.0, 90.0 - target_dx * 35.0))
            self._target_tilt = max(30.0, min(150.0, 90.0 + target_dy * 30.0))
            intervened = True

        if self.state == "TARGET_INTERVENE":
            if now_s >= self._intervene_until:
                self.state = self.prev_active_mode
            else:
                return FsmOutput(
                    "TARGET_INTERVENE", 0.0, 0.0, self._target_pan, self._target_tilt, 1, 1, 0, 0, intervened
                )

        if self.state == "MANUAL_TELEOP":
            if now_s - self._last_teleop_ts > self.teleop_timeout_s:
                return FsmOutput("MANUAL_TELEOP", 0.0, 0.0, 90.0, 90.0, 0, 0, 0, 0)
            return FsmOutput("MANUAL_TELEOP", self._teleop_v, self._teleop_omega, 90.0, 90.0, 0, 0, 0, 0)

        if self.state == "AUTO_PATROL":
            return FsmOutput("AUTO_PATROL", patrol_v, patrol_omega, 90.0, 90.0, 0, 0, 0, 0)

        return FsmOutput("IDLE", 0.0, 0.0, 90.0, 90.0, 0, 0, 0, 0)
