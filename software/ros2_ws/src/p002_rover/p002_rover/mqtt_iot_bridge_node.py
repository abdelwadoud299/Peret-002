"""ROS 2 Humble mqtt_iot_bridge_node: bridges ROS 2 topics to authenticated Mosquitto."""

import json
import os
from datetime import datetime, timezone

import paho.mqtt.client as mqtt
import rclpy
from geometry_msgs.msg import Twist
from rclpy.node import Node
from std_msgs.msg import Bool, Int32, String


class MqttIotBridgeNode(Node):
    def __init__(self) -> None:
        super().__init__("mqtt_iot_bridge_node")
        host = os.environ.get("PERET_MQTT_HOST", "127.0.0.1")
        port = int(os.environ.get("PERET_MQTT_PORT", "1883"))
        user = os.environ.get("PERET_MQTT_USER", "peret002")
        pw = os.environ.get("PERET_MQTT_PASS", "peret002_dev")

        self.fsm_state = "IDLE"
        self.fault = 0

        self.pub_teleop = self.create_publisher(Twist, "/teleop/cmd_vel", 10)
        self.pub_mode = self.create_publisher(String, "/fsm/mode_req", 10)
        self.pub_estop = self.create_publisher(Bool, "/system/estop", 10)
        self.pub_reset = self.create_publisher(Bool, "/safety/reset_req", 10)

        self.create_subscription(String, "/esp32/telemetry_json", self._on_tel, 10)
        self.create_subscription(String, "/fsm/state", self._on_fsm, 10)
        self.create_subscription(Int32, "/safety/fault", self._on_fault, 10)
        self.create_subscription(String, "/interventions/event", self._on_intervention, 10)

        self.client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="p002-ros2-mqtt-bridge")
        self.client.username_pw_set(user, pw)
        self.client.will_set("peret002/status/availability", "offline", qos=1, retain=True)
        self.client.on_connect = self._on_mqtt_connect
        self.client.on_message = self._on_mqtt_message
        self.client.connect_async(host, port, keepalive=15)
        self.client.loop_start()

    def _on_mqtt_connect(self, client, userdata, flags, reason_code, properties=None) -> None:
        if reason_code == 0:
            client.publish("peret002/status/availability", "online", qos=1, retain=True)
            client.subscribe([
                ("peret002/cmd/teleop", 0),
                ("peret002/cmd/mode", 1),
                ("peret002/cmd/estop", 2),
                ("peret002/cmd/reset", 2),
            ])

    def _on_mqtt_message(self, client, userdata, msg) -> None:
        try:
            data = json.loads(msg.payload.decode("utf-8"))
        except Exception:
            return
        if msg.topic == "peret002/cmd/teleop":
            tw = Twist()
            tw.linear.x = float(data.get("v", 0.0))
            tw.angular.z = float(data.get("omega", 0.0))
            self.pub_teleop.publish(tw)
        elif msg.topic == "peret002/cmd/mode":
            self.pub_mode.publish(String(data=str(data.get("mode", "IDLE"))))
        elif msg.topic == "peret002/cmd/estop" and data.get("estop"):
            self.pub_estop.publish(Bool(data=True))
        elif msg.topic == "peret002/cmd/reset" and data.get("reset"):
            self.pub_reset.publish(Bool(data=True))

    def _publish_shadow(self) -> None:
        self.client.publish(
            "peret002/state/shadow",
            json.dumps({
                "fsm": self.fsm_state,
                "fault": self.fault,
                "target_led": self.fsm_state == "TARGET_INTERVENE",
                "ts": datetime.now(timezone.utc).isoformat(),
            }),
            qos=1,
            retain=True,
        )

    def _on_fsm(self, msg: String) -> None:
        if msg.data != self.fsm_state:
            self.fsm_state = msg.data
            self._publish_shadow()

    def _on_fault(self, msg: Int32) -> None:
        if msg.data != self.fault:
            self.fault = msg.data
            self._publish_shadow()

    def _on_intervention(self, msg: String) -> None:
        self.client.publish("peret002/events/intervention", msg.data, qos=1)

    def _on_tel(self, msg: String) -> None:
        try:
            d = json.loads(msg.data)
        except Exception:
            return
        self.client.publish("peret002/telemetry/motion", json.dumps({
            "v": d.get("v_meas", 0.0),
            "omega": d.get("w_meas", 0.0),
            "yaw": d.get("yaw", 0.0),
            "pitch": d.get("pitch", 0.0),
            "roll": d.get("roll", 0.0),
        }), qos=0)
        self.client.publish("peret002/telemetry/sensors", json.dumps({
            "fl": d.get("fl", 0), "fr": d.get("fr", 0),
            "rl": d.get("rl", 0), "rr": d.get("rr", 0),
            "batt_v": d.get("batt_v", 0.0),
        }), qos=0)


def main() -> None:
    rclpy.init()
    node = MqttIotBridgeNode()
    rclpy.spin(node)
    node.client.loop_stop()
    node.client.disconnect()
    node.destroy_node()
    rclpy.shutdown()
