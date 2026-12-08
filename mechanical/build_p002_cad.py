"""Manufacturable FreeCAD B-Rep Generator for PERET-002 (P002) 6WD Rocker-Bogie.

Outputs:
  - mechanical/cad/p002_chassis.FCStd        (Native FreeCAD assembly)
  - mechanical/cad/p002_chassis.step         (Full STEP AP214 assembly)
  - mechanical/cad/laser_cut/main_deck.dxf   (2D DXF for 4mm laser cutting)
  - mechanical/cad/print_stl/*.stl           (Individual 3D-printable parts)
"""

import math
import os
import FreeCAD as App
import Part
import importDXF

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CAD_DIR = os.path.join(BASE_DIR, "cad")
LASER_DIR = os.path.join(CAD_DIR, "laser_cut")
STL_DIR = os.path.join(CAD_DIR, "print_stl")
for d in (CAD_DIR, LASER_DIR, STL_DIR):
    os.makedirs(d, exist_ok=True)


def make_link_bar(p1: App.Vector, p2: App.Vector, width: float, thickness: float, bore_r: float = 2.6) -> Part.Shape:
    """Create a rounded-end link bar in the XZ plane extruded along Y, with pivot bores."""
    dx = p2.x - p1.x
    dz = p2.z - p1.z
    length = math.hypot(dx, dz)
    angle_deg = math.degrees(math.atan2(dz, dx))

    # Build bar along +X from (0,0,0), centered in Z, extruded +Y
    bar = Part.makeBox(length, thickness, width, App.Vector(0, 0, -width / 2.0))
    c1 = Part.makeCylinder(width / 2.0, thickness, App.Vector(0, 0, 0), App.Vector(0, 1, 0))
    c2 = Part.makeCylinder(width / 2.0, thickness, App.Vector(length, 0, 0), App.Vector(0, 1, 0))
    shape = bar.fuse(c1).fuse(c2)

    h1 = Part.makeCylinder(bore_r, thickness + 2.0, App.Vector(0, -1.0, 0), App.Vector(0, 1, 0))
    h2 = Part.makeCylinder(bore_r, thickness + 2.0, App.Vector(length, -1.0, 0), App.Vector(0, 1, 0))
    shape = shape.cut(h1).cut(h2)

    shape.rotate(App.Vector(0, 0, 0), App.Vector(0, -1, 0), angle_deg)
    shape.translate(p1)
    return shape


def make_motor_clamp(center: App.Vector, y_dir: float) -> Part.Shape:
    """Create a JGA25-370 motor clamp housing (OD=25.4mm bore) at wheel hub."""
    outer = Part.makeCylinder(17.0, 32.0, App.Vector(center.x, center.y, center.z), App.Vector(0, y_dir, 0))
    bore = Part.makeCylinder(12.7, 34.0, App.Vector(center.x, center.y - y_dir, center.z), App.Vector(0, y_dir, 0))
    return outer.cut(bore)


def make_hole(x: float, y: float, z: float, r: float, h: float) -> Part.Shape:
    return Part.makeCylinder(r, h, App.Vector(x, y, z - 1.0), App.Vector(0, 0, 1))


doc = App.newDocument("PERET_002_Manufacturable")

# --- Core Envelope ---
DECK_L, DECK_W, DECK_T = 280.0, 200.0, 4.0
DECK_Z = 115.0
WHEEL_R, WHEEL_W = 42.5, 32.0
TRACK_HALF = 170.0
ARM_Y_OFFSET = 128.0  # Center Y of rocker/bogie links
ARM_T = 10.0

AXLE_X = [150.0, 0.0, -150.0]  # Front, Mid, Rear
ROCKER_PIVOT_XZ = (40.0, DECK_Z)
BOGIE_PIVOT_XZ = (-75.0, 82.0)

# 1. Main Laser-Cut Deck with Real Mounting Patterns
deck_shape = Part.makeBox(DECK_L, DECK_W, DECK_T, App.Vector(-DECK_L / 2, -DECK_W / 2, DECK_Z))
cutouts = []

# Raspberry Pi 4 (58 x 49 mm, M2.5 -> r=1.45mm) centered at x=-20, y=0
for dx in (-29.0, 29.0):
    for dy in (-24.5, 24.5):
        cutouts.append(make_hole(-20.0 + dx, dy, DECK_Z, 1.45, DECK_T + 2.0))

# Left & Right BTS7960 Drivers (45 x 45 mm, M3 -> r=1.65mm)
for cy in (-65.0, 65.0):
    for dx in (-22.5, 22.5):
        for dy in (-22.5, 22.5):
            cutouts.append(make_hole(45.0 + dx, cy + dy, DECK_Z, 1.65, DECK_T + 2.0))

# Hardware E-Stop Cutout (22.5 mm panel hole) at rear-center
cutouts.append(make_hole(-112.0, 0.0, DECK_Z, 11.25, DECK_T + 2.0))

# Front Pan-Tilt Gimbal Base (4x M3)
for dx in (-14.0, 14.0):
    for dy in (-14.0, 14.0):
        cutouts.append(make_hole(118.0 + dx, dy, DECK_Z, 1.65, DECK_T + 2.0))

# 4x Cable Pass Slots
for sx in (-65.0, 80.0):
    for sy in (-45.0, 45.0):
        cutouts.append(Part.makeBox(18.0, 5.0, DECK_T + 2.0, App.Vector(sx - 9.0, sy - 2.5, DECK_Z - 1.0)))

for c in cutouts:
    deck_shape = deck_shape.cut(c)

deck_obj = doc.addObject("Part::Feature", "Main_Deck")
deck_obj.Shape = deck_shape

# 2. Articulated Rocker-Bogie, Motor Clamps, & 6x Wheels
all_shapes = [deck_shape]
wheel_shapes = []
rocker_sample = None
bogie_sample = None
wheel_sample = None

for side, sy in [("L", 1.0), ("R", -1.0)]:
    y_arm = sy * ARM_Y_OFFSET - (ARM_T / 2.0)
    p_rocker = App.Vector(ROCKER_PIVOT_XZ[0], y_arm, ROCKER_PIVOT_XZ[1])
    p_bogie = App.Vector(BOGIE_PIVOT_XZ[0], y_arm, BOGIE_PIVOT_XZ[1])
    p_wf = App.Vector(AXLE_X[0], y_arm, WHEEL_R)
    p_wm = App.Vector(AXLE_X[1], y_arm, WHEEL_R)
    p_wr = App.Vector(AXLE_X[2], y_arm, WHEEL_R)

    # Rocker: Front Wheel -> Main Pivot -> Bogie Pivot
    r_front = make_link_bar(p_wf, p_rocker, width=20.0, thickness=ARM_T, bore_r=2.6)
    r_rear = make_link_bar(p_rocker, p_bogie, width=20.0, thickness=ARM_T, bore_r=2.6)
    r_up = make_link_bar(p_rocker, App.Vector(ROCKER_PIVOT_XZ[0], y_arm, DECK_Z + 32.0), width=16.0, thickness=ARM_T, bore_r=2.6)
    rocker_shape = r_front.fuse(r_rear).fuse(r_up)

    # Bogie: Middle Wheel -> Bogie Pivot -> Rear Wheel
    b_front = make_link_bar(p_wm, p_bogie, width=18.0, thickness=ARM_T, bore_r=2.6)
    b_rear = make_link_bar(p_bogie, p_wr, width=18.0, thickness=ARM_T, bore_r=2.6)
    bogie_shape = b_front.fuse(b_rear)

    # Motor Clamps at each axle
    for wx in AXLE_X:
        clamp_y = sy * (ARM_Y_OFFSET + ARM_T / 2.0)
        clamp = make_motor_clamp(App.Vector(wx, clamp_y, WHEEL_R), -sy)
        bogie_shape = bogie_shape.fuse(clamp) if wx <= 0 else rocker_shape.fuse(clamp)
        if wx > 0:
            rocker_shape = bogie_shape if False else rocker_shape.fuse(clamp)

    # Pivot Bracket connecting Deck side to Rocker Pivot
    piv_y = sy * 100.0 if sy > 0 else -ARM_Y_OFFSET
    piv_span = abs(ARM_Y_OFFSET - 100.0) + ARM_T
    piv_box = Part.makeBox(24.0, piv_span, 20.0, App.Vector(ROCKER_PIVOT_XZ[0] - 12.0, sy * 100.0 if sy > 0 else -(100.0 + piv_span), DECK_Z - 10.0))
    piv_obj = doc.addObject("Part::Feature", f"Pivot_Mount_{side}")
    piv_obj.Shape = piv_box
    all_shapes.append(piv_box)

    r_obj = doc.addObject("Part::Feature", f"Rocker_Arm_{side}")
    r_obj.Shape = rocker_shape
    b_obj = doc.addObject("Part::Feature", f"Bogie_Link_{side}")
    b_obj.Shape = bogie_shape
    all_shapes.extend([rocker_shape, bogie_shape])

    if rocker_sample is None:
        rocker_sample = rocker_shape
        bogie_sample = bogie_shape

    # 3x Wheels per side
    for idx, wx in enumerate(AXLE_X):
        wy = sy * TRACK_HALF - (WHEEL_W / 2.0)
        w_cyl = Part.makeCylinder(WHEEL_R, WHEEL_W, App.Vector(wx, wy, WHEEL_R), App.Vector(0, 1, 0))
        hub_cut = Part.makeCylinder(2.1, WHEEL_W + 2.0, App.Vector(wx, wy - 1.0, WHEEL_R), App.Vector(0, 1, 0))
        w_shape = w_cyl.cut(hub_cut)
        w_obj = doc.addObject("Part::Feature", f"Wheel_{side}_{idx}")
        w_obj.Shape = w_shape
        wheel_shapes.append(w_shape)
        all_shapes.append(w_shape)
        if wheel_sample is None:
            wheel_sample = w_shape

# 3. Differential Bar (links Left & Right Rockers across top of deck)
diff_bar = Part.makeBox(14.0, 2.0 * ARM_Y_OFFSET, 8.0, App.Vector(ROCKER_PIVOT_XZ[0] - 7.0, -ARM_Y_OFFSET, DECK_Z + 36.0))
diff_piv = Part.makeCylinder(8.0, 18.0, App.Vector(ROCKER_PIVOT_XZ[0], 0.0, DECK_Z + 22.0), App.Vector(0, 0, 1))
diff_shape = diff_bar.fuse(diff_piv)
diff_obj = doc.addObject("Part::Feature", "Differential_Bar")
diff_obj.Shape = diff_shape
all_shapes.append(diff_shape)

# 4. Payload & Compute Reference Envelopes (Pi 4 + Pan-Tilt)
pi_box = Part.makeBox(85.0, 56.0, 22.0, App.Vector(-62.5, -28.0, DECK_Z + DECK_T + 8.0))
pi_obj = doc.addObject("Part::Feature", "RaspberryPi4_Envelope")
pi_obj.Shape = pi_box
all_shapes.append(pi_box)

gimbal_box = Part.makeBox(42.0, 42.0, 50.0, App.Vector(97.0, -21.0, DECK_Z + DECK_T))
gimbal_obj = doc.addObject("Part::Feature", "PanTilt_Gimbal")
gimbal_obj.Shape = gimbal_box
all_shapes.append(gimbal_box)

doc.recompute()

# --- Automated Clearance Verification ---
min_wd = min(w.distToShape(deck_shape)[0] for w in wheel_shapes)
print(f"[CAD] Min Wheel-to-Deck clearance: {min_wd:.2f} mm")
assert min_wd > 25.0, f"Clearance violation: {min_wd}"

# --- Exports ---
fcstd_path = os.path.join(CAD_DIR, "p002_chassis.FCStd")
step_path = os.path.join(CAD_DIR, "p002_chassis.step")
dxf_path = os.path.join(LASER_DIR, "main_deck.dxf")

doc.saveAs(fcstd_path)
Part.makeCompound(all_shapes).exportStep(step_path)
importDXF.export([deck_obj], dxf_path)

rocker_sample.exportStl(os.path.join(STL_DIR, "rocker_arm.stl"))
bogie_sample.exportStl(os.path.join(STL_DIR, "bogie_link.stl"))
diff_shape.exportStl(os.path.join(STL_DIR, "diff_bar.stl"))
wheel_sample.exportStl(os.path.join(STL_DIR, "wheel_85mm.stl"))
deck_shape.exportStl(os.path.join(STL_DIR, "main_deck_preview.stl"))
Part.makeCompound(all_shapes).exportStl(os.path.join(CAD_DIR, "p002_chassis.stl"))

print("[CAD] Exported FCStd, STEP, DXF, and individual STLs successfully.")
