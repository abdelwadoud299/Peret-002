"""Train YOLOv8n with domain-shift augmentations and benchmark 320x320 ONNX Runtime CPU FPS."""

import argparse
import time
from pathlib import Path


def train_and_export(data_yaml: str, epochs: int = 50, imgsz: int = 320) -> Path:
    from ultralytics import YOLO

    model = YOLO("yolov8n.pt")
    model.train(
        data=data_yaml,
        epochs=epochs,
        imgsz=imgsz,
        batch=16,
        # Domain-shift robustness for indoor hall lighting & backgrounds
        hsv_h=0.02,
        hsv_s=0.6,
        hsv_v=0.4,
        fliplr=0.5,
        flipud=0.2,
        mosaic=1.0,
        project="runs",
        name="p002_yolov8n_320",
    )
    onnx_path = Path(model.export(format="onnx", imgsz=imgsz, simplify=True, opset=12))
    return onnx_path


def benchmark_onnx(onnx_path: str, imgsz: int = 320, iters: int = 50) -> None:
    import numpy as np
    import onnxruntime as ort

    sess = ort.InferenceSession(onnx_path, providers=["CPUExecutionProvider"])
    inp_name = sess.get_inputs()[0].name
    dummy = np.random.rand(1, 3, imgsz, imgsz).astype(np.float32)

    for _ in range(5):
        sess.run(None, {inp_name: dummy})

    t0 = time.perf_counter()
    for _ in range(iters):
        sess.run(None, {inp_name: dummy})
    dt = time.perf_counter() - t0
    fps = iters / dt
    print(f"[Benchmark] {onnx_path} @ {imgsz}x{imgsz} CPU: {fps:.2f} FPS ({(dt/iters)*1000:.1f} ms/frame)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", default="dataset.yaml")
    parser.add_argument("--epochs", type=int, default=50)
    parser.add_argument("--imgsz", type=int, default=320)
    parser.add_argument("--bench-only", help="Path to existing .onnx file to benchmark")
    args = parser.parse_args()

    if args.bench_only:
        benchmark_onnx(args.bench_only, imgsz=args.imgsz)
    else:
        exported = train_and_export(args.data, epochs=args.epochs, imgsz=args.imgsz)
        benchmark_onnx(str(exported), imgsz=args.imgsz)
