"""Render Isometric, Side (XZ), and Top (XY) PNG views from p002_chassis.stl."""

import os
import struct
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection


def load_stl(path: str) -> np.ndarray:
    with open(path, "rb") as f:
        head = f.read(80)
        if head.lstrip().startswith(b"solid"):
            f.seek(0)
            verts = []
            for line in f:
                if b"vertex" in line:
                    parts = line.split()
                    verts.append([float(parts[1]), float(parts[2]), float(parts[3])])
            arr = np.array(verts, dtype=np.float32)
            return arr.reshape(-1, 3, 3)
        n_tri = struct.unpack("<I", f.read(4))[0]
        dtype = np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("attr", "<u2")])
        return np.fromfile(f, dtype=dtype, count=n_tri)["v"]


CAD_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cad")
tris = load_stl(os.path.join(CAD_DIR, "p002_chassis.stl"))
if len(tris) > 10000:
    idx = np.linspace(0, len(tris) - 1, 10000, dtype=int)
    tris = tris[idx]

fig = plt.figure(figsize=(15, 5), dpi=140)
views = [
    ("Isometric", 25, -45),
    ("Side (XZ)", 0, -90),
    ("Top (XY)", 90, -90),
]

for i, (title, elev, azim) in enumerate(views, 1):
    ax = fig.add_subplot(1, 3, i, projection="3d")
    coll = Poly3DCollection(tris, alpha=0.75, facecolor="#38bdf8", edgecolor="#0f172a", linewidths=0.12)
    ax.add_collection3d(coll)
    ax.set_xlim(-220, 220)
    ax.set_ylim(-220, 220)
    ax.set_zlim(0, 220)
    ax.set_box_aspect([1, 1, 0.55])
    ax.view_init(elev=elev, azim=azim)
    ax.set_title(title, fontsize=11, fontweight="bold")
    ax.set_xlabel("X (mm)")
    ax.set_ylabel("Y (mm)")
    ax.set_zlabel("Z (mm)")

plt.tight_layout()
out_png = os.path.join(CAD_DIR, "p002_cad_preview.png")
plt.savefig(out_png)
print(f"[Render] Saved {out_png} ({len(tris)} tris)")
