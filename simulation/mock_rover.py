"""PERET-002 (P002) Software-in-the-Loop (SIL) Mock Rover.

Simulates the 6WD rover, 5-state FSM, ToF obstacle turnaround, 500 ms UI teleop timeout,
5 s target cooldown, LWT availability, and retained state shadow over Mosquitto MQTT.
"""

import io
import json
import math
import os
import random
import time
import urllib.request
from datetime import datetime, timezone

import paho.mqtt.client as mqtt
try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = None

MQTT_HOST = os.environ.get("PERET_MQTT_HOST", "127.0.0.1")
MQTT_PORT = int(os.environ.get("PERET_MQTT_PORT", "1883"))
MQTT_USER = os.environ.get("PERET_MQTT_USER", "peret002")
MQTT_PASS = os.environ.get("PERET_MQTT_PASS", "peret002_dev")


class MockRover:
    def __init__(self) -> None:
        self.fsm = "IDLE"
        self.prev_active_mode = "IDLE"
        self.fault = 0
        self.target_led = False

        self.v = 0.0
        self.omega = 0.0
        self.yaw = 0.0
        self.batt_v = 12.2

        self.last_teleop_ts = 0.0
        self.teleop_v = 0.0
        self.teleop_omega = 0.0

        self.intervene_until = 0.0
        self.cooldown_until = 0.0
        self.turn_until = 0.0
        self.event_id = 0

        self.client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="p002-sil-mock-rover")
        self.client.username_pw_set(MQTT_USER, MQTT_PASS)
        self.client.will_set("peret002/status/availability", payload="offline", qos=1, retain=True)
        self.client.on_connect = self._on_connect
        self.client.on_message = self._on_message

    def _on_connect(self, client, userdata, flags, reason_code, properties=None):
        if reason_code == 0:
            print("[SIL] Connected to Mosquitto MQTT")
            client.publish("peret002/status/availability", "online", qos=1, retain=True)
            client.subscribe([
                ("peret002/cmd/teleop", 0),
                ("peret002/cmd/mode", 1),
                ("peret002/cmd/estop", 2),
                ("peret002/cmd/reset", 2),
            ])
            self._publish_shadow()

    def _on_message(self, client, userdata, msg):
        try:
            data = json.loads(msg.payload.decode("utf-8"))
        except Exception:
            return

        now = time.time()
        if msg.topic == "peret002/cmd/estop" and data.get("estop"):
            self.fsm = "ESTOP_FAULT"
            self.fault = 8
            self.v = 0.0
            self.omega = 0.0
            self.target_led = False
            self._publish_shadow()
        elif msg.topic == "peret002/cmd/reset" and data.get("reset"):
            if self.fsm == "ESTOP_FAULT":
                self.fault = 0
                self.fsm = "IDLE"
                self._publish_shadow()
        elif msg.topic == "peret002/cmd/mode":
            if self.fsm == "ESTOP_FAULT":
                return
            req = data.get("mode", "IDLE")
            if req in ("IDLE", "MANUAL_TELEOP", "AUTO_PATROL"):
                self.fsm = req
                self.prev_active_mode = req
                if req == "IDLE":
                    self.v = 0.0
                    self.omega = 0.0
                self._publish_shadow()
        elif msg.topic == "peret002/cmd/teleop":
            if self.fsm == "MANUAL_TELEOP":
                self.teleop_v = float(data.get("v", 0.0))
                self.teleop_omega = float(data.get("omega", 0.0))
                self.last_teleop_ts = now

    def _publish_shadow(self) -> None:
        payload = {
            "fsm": self.fsm,
            "fault": self.fault,
            "target_led": self.target_led,
            "ts": datetime.now(timezone.utc).isoformat(),
        }
        self.client.publish("peret002/state/shadow", json.dumps(payload), qos=1, retain=True)

    def step(self, dt: float) -> None:
        now = time.time()
        fl = int(950 + 180 * math.sin(now * 0.7))
        fr = int(920 + 180 * math.cos(now * 0.6))
        rl, rr = 1200, 1180

        if self.fsm == "MANUAL_TELEOP":
            if now - self.last_teleop_ts > 0.5:
                self.v = 0.0
                self.omega = 0.0
            else:
                self.v = self.teleop_v
                self.omega = self.teleop_omega
        elif self.fsm == "AUTO_PATROL":
            if fl < 300 or fr < 300:
                self.turn_until = now + 2.0
            if now < self.turn_until:
                self.v = 0.0
                self.omega = 1.57
            else:
                self.v = 0.20
                self.omega = 0.0
                if now > self.cooldown_until and random.random() < 0.02:
                    self.prev_active_mode = "AUTO_PATROL"
                    self.fsm = "TARGET_INTERVENE"
                    self.v = 0.0
                    self.omega = 0.0
                    self.target_led = True
                    self.intervene_until = now + 1.5
                    self.cooldown_until = now + 6.5
                    self.event_id += 1
                    evt = {
                        "id": self.event_id,
                        "class": random.choice(["weed", "diseased_leaf"]),
                        "conf": round(random.uniform(0.76, 0.94), 2),
                        "pan": round(random.uniform(75, 105), 1),
                        "tilt": round(random.uniform(80, 100), 1),
                        "ts": datetime.now(timezone.utc).isoformat(),
                    }
                    self.client.publish("peret002/events/intervention", json.dumps(evt), qos=1)
                    self._publish_shadow()
        elif self.fsm == "TARGET_INTERVENE":
            self.v = 0.0
            self.omega = 0.0
            if now >= self.intervene_until:
                self.target_led = False
                self.fsm = self.prev_active_mode
                self._publish_shadow()

        self.yaw = (self.yaw + math.degrees(self.omega) * dt) % 360.0
        self.batt_v = max(10.8, self.batt_v - 0.0001 * dt)

        motion = {
            "v": round(self.v, 3),
            "omega": round(self.omega, 3),
            "yaw": round(self.yaw, 1),
            "pitch": round(0.8 * math.sin(now), 2),
            "roll": round(0.5 * math.cos(now), 2),
        }
        sensors = {
            "fl": fl,
            "fr": fr,
            "rl": rl,
            "rr": rr,
            "batt_v": round(self.batt_v, 2),
            "cpu_temp": 48,
        }
        self.client.publish("peret002/telemetry/motion", json.dumps(motion), qos=0)
        self.client.publish("peret002/telemetry/sensors", json.dumps(sensors), qos=0)

    def push_mock_frame(self) -> None:
        if Image is None:
            return
        img = Image.new("RGB", (640, 360), (24, 34, 24))
        draw = ImageDraw.Draw(img)
        # Simulated crop row + leaf/weed shapes + YOLOv8n bounding box
        draw.rectangle([0, 210, 640, 360], fill=(42, 34, 26))
        draw.ellipse([110, 150, 220, 240], fill=(34, 139, 34))
        draw.ellipse([360, 170, 455, 255], fill=(154, 205, 50))
        draw.rectangle([355, 165, 460, 260], outline=(245, 158, 11), width=3)
        draw.text((358, 148), "weed 0.89 (dx:+0.14)", fill=(245, 158, 11))
        draw.line([(320, 160), (320, 200)], fill=(56, 189, 248), width=2)
        draw.line([(300, 180), (340, 180)], fill=(56, 189, 248), width=2)
        draw.text((14, 12), f"PERET-002 Edge AI Vision | FSM: {self.fsm}", fill=(217, 236, 207))
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=78)
        try:
            url = os.environ.get("PERET_FRAME_URL", "http://127.0.0.1:8000/api/internal/frame")
            req = urllib.request.Request(url, data=buf.getvalue(), method="POST")
            urllib.request.urlopen(req, timeout=0.1)
        except Exception:
            pass

    def run(self) -> None:
        self.client.connect(MQTT_HOST, MQTT_PORT, keepalive=15)
        self.client.loop_start()
        tick = 0
        try:
            while True:
                self.step(0.1)
                if tick % 5 == 0:
                    self.push_mock_frame()
                tick += 1
                time.sleep(0.1)
        except KeyboardInterrupt:
            self.client.publish("peret002/status/availability", "offline", qos=1, retain=True)
            self.client.loop_stop()
            self.client.disconnect()


if __name__ == "__main__":
    MockRover().run()
