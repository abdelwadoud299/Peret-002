"""Generate a labeled component callout diagram from p002_iso.png."""

import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.image as mpimg

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VIEWS_DIR = os.path.join(ROOT, "docs", "04_reports_and_slides", "cad_views")
IN_PNG = os.path.join(VIEWS_DIR, "p002_iso.png")
OUT_PNG = os.path.join(VIEWS_DIR, "p002_labeled_architecture.png")

img = mpimg.imread(IN_PNG)
h, w = img.shape[:2]

fig, ax = plt.subplots(figsize=(12.8, 7.0), dpi=150)
fig.patch.set_facecolor("#212121")
ax.set_facecolor("#212121")
ax.imshow(img)
ax.axis("off")

labels = [
    ("Hardware E-Stop", (425, 196), (165, 75), "#ef4444"),
    ("ESP32 WROOM-32\n(Real-Time MCU)", (482, 192), (345, 48), "#94a3b8"),
    ("Raspberry Pi 4B\n(ROS 2 + YOLOv8n + MQTT)", (478, 245), (145, 190), "#22c55e"),
    ("Bogie Link (L/R)", (345, 298), (110, 315), "#14b8a6"),
    ("Rocker Arm + Pivot", (445, 335), (125, 435), "#14b8a6"),
    ("6x Ø85mm Wheels", (490, 428), (330, 505), "#cbd5e1"),
    ("Differential Bar\n(Pitch Equalizer)", (575, 215), (565, 48), "#f59e0b"),
    ("Diff Center Tower\n(Bolted to Deck)", (543, 255), (755, 62), "#cbd5e1"),
    ("2x BTS7960\nMotor Drivers", (605, 245), (835, 138), "#3b82f6"),
    ("Pan-Tilt Gimbal\n(2x SG90 + LED/Buzzer)", (588, 290), (845, 232), "#60a5fa"),
    ("4x VL53L0X ToF\n(Corner Brackets)", (538, 362), (835, 365), "#c084fc"),
    ("6x JGA25-370\nEncoder Gearmotors", (665, 345), (830, 475), "#e2e8f0"),
]

for text, xy, xytext, color in labels:
    ax.annotate(
        text,
        xy=xy,
        xytext=xytext,
        color="#f8fafc",
        fontsize=8.5,
        fontweight="bold",
        ha="center",
        va="center",
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#0f172a", edgecolor=color, linewidth=1.4, alpha=0.92),
        arrowprops=dict(arrowstyle="->", color=color, lw=1.4, shrinkA=4, shrinkB=4),
    )

ax.set_title(
    "PERET-002 (P002) — 6WD Rocker-Bogie Component Layout (FreeCAD 26.3)",
    color="#f8fafc",
    fontsize=13,
    fontweight="bold",
    pad=10,
)

# Note about under-deck battery tray
ax.text(
    w * 0.5,
    h - 12,
    "Under-Deck: 3S 18650 Battery Pack in Bolted Tray + Dual 5V Buck Converters + Main Fuse",
    color="#94a3b8",
    fontsize=8.5,
    ha="center",
    va="bottom",
)

plt.tight_layout()
plt.savefig(OUT_PNG, facecolor="#212121", bbox_inches="tight")
print(f"Saved {OUT_PNG}")
