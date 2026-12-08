"""ROS 2 Humble vision_yolo_node: 320x320 ONNX Runtime inference + MJPEG frame push."""

import json
import urllib.request

import cv2
import numpy as np
import onnxruntime as ort
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import CompressedImage
from std_msgs.msg import String


class VisionYoloNode(Node):
    CLASSES = ("healthy_leaf", "diseased_leaf", "weed")

    def __init__(self) -> None:
        super().__init__("vision_yolo_node")
        cam_idx = int(self.declare_parameter("camera_index", 0).value)
        model_path = self.declare_parameter("model_path", "/opt/peret002/yolov8n_320.onnx").value
        self.api_frame_url = self.declare_parameter("api_frame_url", "http://127.0.0.1:8000/api/internal/frame").value
        self.conf_thresh = float(self.declare_parameter("conf_threshold", 0.55).value)

        self.cap = cv2.VideoCapture(cam_idx)
        self.sess = ort.InferenceSession(model_path, providers=["CPUExecutionProvider"])
        self.inp_name = self.sess.get_inputs()[0].name

        self.pub_det = self.create_publisher(String, "/vision/detections", 10)
        self.pub_img = self.create_publisher(CompressedImage, "/vision/annotated_frame", 10)
        self.create_timer(0.15, self._tick)  # ~6.6 Hz target on Pi 4 CPU

    def _tick(self) -> None:
        ok, frame = self.cap.read()
        if not ok:
            return
        h, w = frame.shape[:2]
        resized = cv2.resize(frame, (320, 320))
        blob = (resized[:, :, ::-1].transpose(2, 0, 1).astype(np.float32) / 255.0)[None, ...]

        outputs = self.sess.run(None, {self.inp_name: blob})[0]
        preds = outputs[0].T  # (N, 4 + num_classes)
        best_conf, best_cls, best_box = 0.0, 0, None
        for row in preds:
            scores = row[4:]
            cls_id = int(np.argmax(scores))
            conf = float(scores[cls_id])
            if conf > best_conf and conf >= self.conf_thresh:
                best_conf, best_cls, best_box = conf, cls_id, row[:4]

        if best_box is not None:
            cx, cy, bw, bh = best_box
            dx = float((cx - 160.0) / 160.0)
            dy = float((cy - 160.0) / 160.0)
            cls_name = self.CLASSES[best_cls] if best_cls < len(self.CLASSES) else "weed"
            self.pub_det.publish(String(data=json.dumps({
                "class": cls_name, "conf": round(best_conf, 3), "dx": round(dx, 3), "dy": round(dy, 3),
            })))
            x1 = int((cx - bw / 2) * w / 320.0)
            y1 = int((cy - bh / 2) * h / 320.0)
            x2 = int((cx + bw / 2) * w / 320.0)
            y2 = int((cy + bh / 2) * h / 320.0)
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 200, 255), 2)
            cv2.putText(frame, f"{cls_name} {best_conf:.2f}", (x1, max(20, y1 - 6)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 200, 255), 2)

        ok_jpg, jpg = cv2.imencode(".jpg", frame, [int(cv2.IMWRITE_JPEG_QUALITY), 75])
        if ok_jpg:
            raw = jpg.tobytes()
            msg = CompressedImage()
            msg.format = "jpeg"
            msg.data = raw
            self.pub_img.publish(msg)
            try:
                req = urllib.request.Request(self.api_frame_url, data=raw, method="POST")
                urllib.request.urlopen(req, timeout=0.05)
            except Exception:
                pass


def main() -> None:
    rclpy.init()
    node = VisionYoloNode()
    rclpy.spin(node)
    node.cap.release()
    node.destroy_node()
    rclpy.shutdown()
