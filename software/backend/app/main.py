import asyncio
import json
import os
import threading
import time
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import Optional

import paho.mqtt.client as mqtt
from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from .db import (
    DEFAULT_DB_PATH,
    init_db,
    insert_fault_event,
    insert_intervention,
    insert_telemetry_snapshot,
    sync_since,
)

MQTT_HOST = os.environ.get("PERET_MQTT_HOST", "127.0.0.1")
MQTT_PORT = int(os.environ.get("PERET_MQTT_PORT", "1883"))
MQTT_USER = os.environ.get("PERET_MQTT_USER", "peret002")
MQTT_PASS = os.environ.get("PERET_MQTT_PASS", "peret002_dev")
ENABLE_MQTT = os.environ.get("PERET_ENABLE_MQTT", "1") == "1"


class FrameStore:
    """Thread-safe holder for the latest annotated JPEG frame."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._frame: Optional[bytes] = None
        self._updated_at: float = 0.0

    def update(self, jpeg_bytes: bytes) -> None:
        with self._lock:
            self._frame = jpeg_bytes
            self._updated_at = time.time()

    def get(self) -> Optional[bytes]:
        with self._lock:
            return self._frame


class MqttIngestor:
    """Subscribes to rover MQTT topics and persists Store-and-Forward records to SQLite."""

    def __init__(self, db_path: str) -> None:
        self.db_path = db_path
        self.connected = False
        self._last_tel_ts = 0.0
        self._latest_motion = {"v": 0.0, "omega": 0.0, "yaw": 0.0}
        self._latest_fsm = "IDLE"
        self._last_fault = 0
        self.client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="p002-backend-ingestor")
        if MQTT_USER:
            self.client.username_pw_set(MQTT_USER, MQTT_PASS)
        self.client.on_connect = self._on_connect
        self.client.on_disconnect = self._on_disconnect
        self.client.on_message = self._on_message

    def _on_connect(self, client, userdata, flags, reason_code, properties=None):
        self.connected = (reason_code == 0)
        if self.connected:
            client.subscribe([
                ("peret002/events/intervention", 1),
                ("peret002/state/shadow", 1),
                ("peret002/telemetry/motion", 0),
                ("peret002/telemetry/sensors", 0),
            ])

    def _on_disconnect(self, client, userdata, flags, reason_code, properties=None):
        self.connected = False

    def _on_message(self, client, userdata, msg):
        try:
            payload = json.loads(msg.payload.decode("utf-8"))
        except Exception:
            return

        now_iso = datetime.now(timezone.utc).isoformat()
        topic = msg.topic

        if topic == "peret002/events/intervention":
            insert_intervention(
                ts=payload.get("ts", now_iso),
                class_name=str(payload.get("class", "unknown")),
                confidence=float(payload.get("conf", 0.0)),
                pan_deg=float(payload.get("pan", 90.0)),
                tilt_deg=float(payload.get("tilt", 90.0)),
                db_path=self.db_path,
            )
        elif topic == "peret002/state/shadow":
            self._latest_fsm = str(payload.get("fsm", self._latest_fsm))
            fault = int(payload.get("fault", 0))
            if fault != 0 and fault != self._last_fault:
                insert_fault_event(
                    ts=payload.get("ts", now_iso),
                    fault_code=fault,
                    detail=f"FSM={self._latest_fsm} fault={fault}",
                    db_path=self.db_path,
                )
            self._last_fault = fault
        elif topic == "peret002/telemetry/motion":
            self._latest_motion = {
                "v": float(payload.get("v", 0.0)),
                "omega": float(payload.get("omega", 0.0)),
                "yaw": float(payload.get("yaw", 0.0)),
            }
        elif topic == "peret002/telemetry/sensors":
            now = time.time()
            if now - self._last_tel_ts >= 1.0:
                self._last_tel_ts = now
                insert_telemetry_snapshot(
                    ts=now_iso,
                    fsm_state=self._latest_fsm,
                    v=self._latest_motion["v"],
                    omega=self._latest_motion["omega"],
                    yaw=self._latest_motion["yaw"],
                    fl=int(payload.get("fl", 0)),
                    fr=int(payload.get("fr", 0)),
                    rl=int(payload.get("rl", 0)),
                    rr=int(payload.get("rr", 0)),
                    batt_v=float(payload.get("batt_v", 0.0)),
                    db_path=self.db_path,
                )

    def start(self) -> None:
        try:
            self.client.connect_async(MQTT_HOST, MQTT_PORT, keepalive=15)
            self.client.loop_start()
        except Exception:
            self.connected = False

    def stop(self) -> None:
        try:
            self.client.loop_stop()
            self.client.disconnect()
        except Exception:
            pass


frame_store = FrameStore()
ingestor: Optional[MqttIngestor] = None


def create_app(db_path: str = DEFAULT_DB_PATH, enable_mqtt: bool = ENABLE_MQTT) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        global ingestor
        init_db(db_path)
        if enable_mqtt:
            ingestor = MqttIngestor(db_path)
            ingestor.start()
        yield
        if ingestor is not None:
            ingestor.stop()

    app = FastAPI(title="PERET-002 Offline Backend", version="0.1.0", lifespan=lifespan)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/api/health")
    def health():
        return {
            "status": "ok",
            "mqtt_connected": ingestor.connected if ingestor else False,
            "db_path": db_path,
        }

    @app.get("/api/sync")
    def api_sync(
        after_int_id: int = 0,
        after_tel_id: int = 0,
        after_fault_id: int = 0,
        limit: int = 200,
    ):
        return sync_since(
            after_int_id=after_int_id,
            after_tel_id=after_tel_id,
            after_fault_id=after_fault_id,
            limit=limit,
            db_path=db_path,
        )

    @app.get("/api/interventions")
    def api_interventions(limit: int = 200):
        return sync_since(after_int_id=0, limit=limit, db_path=db_path)["interventions"]

    @app.post("/api/internal/frame")
    async def push_frame(request: Request):
        body = await request.body()
        if not body:
            return Response(status_code=400)
        frame_store.update(body)
        return {"ok": True, "bytes": len(body)}

    @app.get("/video_feed")
    async def video_feed():
        async def mjpeg_generator():
            while True:
                frame = frame_store.get()
                if frame is not None:
                    yield (
                        b"--frame\r\n"
                        b"Content-Type: image/jpeg\r\n\r\n" + frame + b"\r\n"
                    )
                await asyncio.sleep(0.1)

        return StreamingResponse(
            mjpeg_generator(),
            media_type="multipart/x-mixed-replace; boundary=frame",
        )

    return app


app = create_app()
