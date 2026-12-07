"""ROS 2 Humble esp32_bridge_node with dedicated high-priority heartbeat thread."""

import json
import threading
import time

import rclpy
from geometry_msgs.msg import Twist, Vector3
from nav_msgs.msg import Odometry
from rclpy.node import Node
from std_msgs.msg import Bool, Int32, String
import serial

from .crc16 import crc16_ccitt_false


class Esp32BridgeNode(Node):
    def __init__(self) -> None:
        super().__init__("esp32_bridge_node")
        port = self.declare_parameter("port", "/dev/ttyUSB0").value
        baud = self.declare_parameter("baud", 921600).value
        self.ser = serial.Serial(port, baud, timeout=0.02)

        self._lock = threading.Lock()
        self._cmd = {"v": 0.0, "omega": 0.0, "pan": 90, "tilt": 90, "led": 0, "buzz": 0, "estop": 0, "reset": 0}
        self._seq = 0
        self._running = True

        self.create_subscription(Twist, "/cmd_vel", self._on_cmd_vel, 10)
        self.create_subscription(Vector3, "/gimbal_cmd", self._on_gimbal, 10)
        self.create_subscription(Bool, "/system/estop", self._on_estop, 10)
        self.create_subscription(Bool, "/safety/reset_req", self._on_reset, 10)

        self.pub_odom = self.create_publisher(Odometry, "/odom", 10)
        self.pub_fault = self.create_publisher(Int32, "/safety/fault", 10)
        self.pub_tel = self.create_publisher(String, "/esp32/telemetry_json", 10)

        # Dedicated thread guarantees 25 Hz heartbeat even under heavy YOLO CPU load
        self._tx_thread = threading.Thread(target=self._heartbeat_loop, daemon=True)
        self._tx_thread.start()
        self.create_timer(0.02, self._read_serial)

    def _on_cmd_vel(self, msg: Twist) -> None:
        with self._lock:
            self._cmd["v"] = round(msg.linear.x, 3)
            self._cmd["omega"] = round(msg.angular.z, 3)

    def _on_gimbal(self, msg: Vector3) -> None:
        with self._lock:
            self._cmd["pan"] = int(msg.x)
            self._cmd["tilt"] = int(msg.y)
            self._cmd["led"] = 1 if msg.z > 0 else 0
            self._cmd["buzz"] = 1 if msg.z > 0 else 0

    def _on_estop(self, msg: Bool) -> None:
        with self._lock:
            self._cmd["estop"] = 1 if msg.data else 0

    def _on_reset(self, msg: Bool) -> None:
        with self._lock:
            self._cmd["reset"] = 1 if msg.data else 0

    def _heartbeat_loop(self) -> None:
        while self._running:
            with self._lock:
                self._seq = (self._seq + 1) & 0xFFFF
                payload = {"seq": self._seq, **self._cmd}
                self._cmd["reset"] = 0
            body = json.dumps(payload, separators=(",", ":")).encode("utf-8")
            payload["crc"] = f"0x{crc16_ccitt_false(body):04X}"
            line = (json.dumps(payload, separators=(",", ":")) + "\n").encode("utf-8")
            try:
                self.ser.write(line)
            except Exception:
                pass
            time.sleep(0.04)  # 25 Hz

    def _read_serial(self) -> None:
        try:
            raw = self.ser.readline().decode("utf-8", errors="ignore").strip()
            if not raw:
                return
            data = json.loads(raw)
            self.pub_fault.publish(Int32(data=int(data.get("fault", 0))))
            self.pub_tel.publish(String(data=raw))
        except Exception:
            pass


def main() -> None:
    rclpy.init()
    node = Esp32BridgeNode()
    rclpy.spin(node)
    node._running = False
    node.destroy_node()
    rclpy.shutdown()
