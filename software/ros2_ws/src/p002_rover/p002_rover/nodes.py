"""ROS 2 Humble nodes: patrol_nav_node, mission_fsm_node, vision_yolo_node, mqtt_iot_bridge_node."""

import json
import time

import rclpy
from geometry_msgs.msg import Twist, Vector3
from rclpy.node import Node
from std_msgs.msg import Bool, Int32, String

from .fsm_logic import MissionFsm


class PatrolNavNode(Node):
    def __init__(self) -> None:
        super().__init__("patrol_nav_node")
        self.fl = 1000
        self.fr = 1000
        self.turn_until = 0.0
        self.create_subscription(String, "/esp32/telemetry_json", self._on_tel, 10)
        self.pub_cmd = self.create_publisher(Twist, "/patrol/cmd_vel", 10)
        self.create_timer(0.05, self._step)

    def _on_tel(self, msg: String) -> None:
        try:
            d = json.loads(msg.data)
            self.fl = int(d.get("fl", 1000))
            self.fr = int(d.get("fr", 1000))
        except Exception:
            pass

    def _step(self) -> None:
        now = time.monotonic()
        tw = Twist()
        if self.fl < 300 or self.fr < 300:
            self.turn_until = now + 2.0
        if now < self.turn_until:
            tw.angular.z = 1.57
        else:
            tw.linear.x = 0.20
        self.pub_cmd.publish(tw)


class MissionFsmNode(Node):
    def __init__(self) -> None:
        super().__init__("mission_fsm_node")
        self.fsm = MissionFsm()
        self.hw_fault = 0
        self.patrol_v = 0.0
        self.patrol_w = 0.0
        self.det = {"conf": 0.0, "dx": 0.0, "dy": 0.0, "class": ""}

        self.create_subscription(Int32, "/safety/fault", lambda m: setattr(self, "hw_fault", m.data), 10)
        self.create_subscription(Twist, "/patrol/cmd_vel", self._on_patrol, 10)
        self.create_subscription(Twist, "/teleop/cmd_vel", self._on_teleop, 10)
        self.create_subscription(String, "/fsm/mode_req", lambda m: self.fsm.request_mode(m.data), 10)
        self.create_subscription(Bool, "/system/estop", lambda m: self.fsm.trigger_estop() if m.data else None, 10)
        self.create_subscription(Bool, "/safety/reset_req", lambda m: self.fsm.reset_fault(self.hw_fault) if m.data else None, 10)
        self.create_subscription(String, "/vision/detections", self._on_det, 10)

        self.pub_vel = self.create_publisher(Twist, "/cmd_vel", 10)
        self.pub_gimbal = self.create_publisher(Vector3, "/gimbal_cmd", 10)
        self.pub_state = self.create_publisher(String, "/fsm/state", 10)
        self.pub_evt = self.create_publisher(String, "/interventions/event", 10)
        self.create_timer(0.05, self._step)

    def _on_patrol(self, msg: Twist) -> None:
        self.patrol_v = msg.linear.x
        self.patrol_w = msg.angular.z

    def _on_teleop(self, msg: Twist) -> None:
        self.fsm.update_teleop(msg.linear.x, msg.angular.z, time.monotonic())

    def _on_det(self, msg: String) -> None:
        try:
            self.det = json.loads(msg.data)
        except Exception:
            pass

    def _step(self) -> None:
        out = self.fsm.step(
            time.monotonic(),
            self.hw_fault,
            self.patrol_v,
            self.patrol_w,
            float(self.det.get("conf", 0.0)),
            float(self.det.get("dx", 0.0)),
            float(self.det.get("dy", 0.0)),
        )
        tw = Twist()
        tw.linear.x = out.v
        tw.angular.z = out.omega
        self.pub_vel.publish(tw)
        self.pub_gimbal.publish(Vector3(x=out.pan, y=out.tilt, z=float(out.led)))
        self.pub_state.publish(String(data=out.state))
        if out.intervened:
            self.pub_evt.publish(json.dumps({
                "class": self.det.get("class", "weed"),
                "conf": self.det.get("conf", 0.0),
                "pan": out.pan,
                "tilt": out.tilt,
            }))
        self.det["conf"] = 0.0


def main_patrol() -> None:
    rclpy.init()
    node = PatrolNavNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


def main_fsm() -> None:
    rclpy.init()
    node = MissionFsmNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
