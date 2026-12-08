"""Generate a clean Agri-Green presentation-styled labeled diagram from the enclosed-box p002_iso.png."""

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

fig, ax = plt.subplots(figsize=(12.8, 7.0), dpi=160)
fig.patch.set_facecolor("#F6FAF4")
ax.set_facecolor("#F6FAF4")
ax.imshow(img)
ax.axis("off")

FOREST = "#194209"
DARK_GREEN = "#1E2E18"
ACCENT = "#4E8A35"
RED = "#B91C1C"

labels = [
    ("Hardware E-Stop", (435, 190), (155, 85), RED),
    ("3 mm Enclosed Box\n(MDF + Smoked Acrylic Lid)", (410, 255), (140, 195), "#9BC487"),
    ("Bogie Link (L/R)", (355, 305), (115, 315), "#9BC487"),
    ("Rocker Arm + 608ZZ Pivot", (452, 330), (135, 435), "#9BC487"),
    ("6x Ø85mm Wheels", (492, 435), (330, 505), "#B7DCA3"),
    ("Diff Center Tower\n(Bolted to Lid)", (538, 250), (505, 50), "#9BC487"),
    ("Differential Bar\n(Pitch Equalizer)", (580, 200), (735, 58), "#F59E0B"),
    ("USB Webcam\n(-25° Front Mast)", (595, 250), (860, 155), "#9BC487"),
    ("Pan-Tilt Gimbal\n(2x SG90 + LED/Buzzer)", (595, 325), (865, 265), "#60A5FA"),
    ("4x VL53L0X ToF\n(Corner Brackets)", (545, 375), (860, 375), "#C084FC"),
    ("6x JGA25-370\nEncoder Gearmotors", (670, 355), (840, 475), "#B7DCA3"),
]

for text, xy, xytext, color in labels:
    ax.annotate(
        text,
        xy=xy,
        xytext=xytext,
        color="#1E2E18",
        fontsize=8.5,
        fontweight="bold",
        ha="center",
        va="center",
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#FFFFFF", edgecolor=color, linewidth=1.6, alpha=0.96),
        arrowprops=dict(arrowstyle="->", color=color, lw=1.6, shrinkA=4, shrinkB=4),
    )

ax.set_title(
    "PERET-002 (P002) — Enclosed 6WD Rocker-Bogie Component Layout",
    color=FOREST,
    fontsize=13,
    fontweight="bold",
    pad=10,
)

ax.text(
    w * 0.5,
    h - 10,
    "Inside Box: Raspberry Pi 4B + ESP32 WROOM-32 + 2x BTS7960 + 3S 18650 Pack + Dual 5V Bucks + Wire Channels",
    color="#1E2E18",
    fontsize=8.5,
    fontweight="bold",
    ha="center",
    va="bottom",
    bbox=dict(boxstyle="round,pad=0.3", facecolor="#D9ECCF", edgecolor="#9BC487", linewidth=1.0),
)

plt.tight_layout()
plt.savefig(OUT_PNG, facecolor="#F6FAF4", bbox_inches="tight")
print(f"Saved {OUT_PNG}")
