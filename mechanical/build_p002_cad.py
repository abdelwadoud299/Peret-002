"""Manufacturable FreeCAD B-Rep Assembly for PERET-002 (P002) 6WD Rocker-Bogie.

Integrates real STEP models (Raspberry Pi 4B, ESP32 DevKit V1, 2x SG90 servos)
with parametric JGA25-370 encoder motors, BTS7960 drivers, 4x VL53L0X ToF sensors,
3S 18650 pack, E-Stop button, articulated rocker-bogie arms, and differential bar.
"""

import math
import os
import FreeCAD as App
import Part
import importDXF

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CAD_DIR = os.path.join(BASE_DIR, "cad")
COMP_DIR = os.path.join(BASE_DIR, "components")
LASER_DIR = os.path.join(CAD_DIR, "laser_cut")
STL_DIR = os.path.join(CAD_DIR, "print_stl")
for d in (CAD_DIR, LASER_DIR, STL_DIR):
    os.makedirs(d, exist_ok=True)


def make_link_bar(p1: App.Vector, p2: App.Vector, width: float, thickness: float, bore_r: float = 2.6) -> Part.Shape:
    dx, dz = p2.x - p1.x, p2.z - p1.z
    length = math.hypot(dx, dz)
    angle_deg = math.degrees(math.atan2(dz, dx))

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


def make_jga25_370(axle_x: float, inner_y: float, sy: float, z: float) -> Part.Shape:
    """Detailed JGA25-370 (OD=25mm) + gearbox + encoder cap + 4mm shaft pointing outward."""
    # Motor + gearbox + encoder body extending inward (-sy) from arm
    d = App.Vector(0, -sy, 0)
    gearbox = Part.makeCylinder(12.5, 21.0, App.Vector(axle_x, inner_y, z), d)
    motor = Part.makeCylinder(12.2, 31.0, App.Vector(axle_x, inner_y - sy * 21.0, z), d)
    encoder = Part.makeCylinder(11.0, 12.0, App.Vector(axle_x, inner_y - sy * 52.0, z), d)
    shaft = Part.makeCylinder(2.0, 20.0, App.Vector(axle_x, inner_y, z), App.Vector(0, sy, 0))
    return gearbox.fuse(motor).fuse(encoder).fuse(shaft)


def make_bts7960(cx: float, cy: float, z: float) -> Part.Shape:
    pcb = Part.makeBox(50.0, 50.0, 2.0, App.Vector(cx - 25.0, cy - 25.0, z))
    heatsink = Part.makeBox(44.0, 26.0, 22.0, App.Vector(cx - 22.0, cy - 13.0, z + 2.0))
    return pcb.fuse(heatsink)


def make_hole(x: float, y: float, z: float, r: float, h: float) -> Part.Shape:
    return Part.makeCylinder(r, h, App.Vector(x, y, z - 1.0), App.Vector(0, 0, 1))


doc = App.newDocument("PERET_002_Assembly")

DECK_L, DECK_W, DECK_T = 280.0, 200.0, 4.0
DECK_Z = 115.0
WHEEL_R, WHEEL_W = 42.5, 32.0
TRACK_HALF = 170.0
ARM_Y_OFFSET = 128.0
ARM_T = 10.0

AXLE_X = [150.0, 0.0, -150.0]
ROCKER_PIVOT_XZ = (40.0, DECK_Z)
BOGIE_PIVOT_XZ = (-75.0, 82.0)

# 1. Laser-Cut Main Deck
deck_shape = Part.makeBox(DECK_L, DECK_W, DECK_T, App.Vector(-DECK_L / 2, -DECK_W / 2, DECK_Z))
cutouts = []
for dx in (-29.0, 29.0):
    for dy in (-24.5, 24.5):
        cutouts.append(make_hole(-20.0 + dx, dy, DECK_Z, 1.45, DECK_T + 2.0))
for cy in (-65.0, 65.0):
    for dx in (-22.5, 22.5):
        for dy in (-22.5, 22.5):
            cutouts.append(make_hole(75.0 + dx, cy + dy, DECK_Z, 1.65, DECK_T + 2.0))
cutouts.append(make_hole(-112.0, 0.0, DECK_Z, 11.25, DECK_T + 2.0))
for dx in (-14.0, 14.0):
    for dy in (-14.0, 14.0):
        cutouts.append(make_hole(118.0 + dx, dy, DECK_Z, 1.65, DECK_T + 2.0))
for sx in (-65.0, 80.0):
    for sy in (-45.0, 45.0):
        cutouts.append(Part.makeBox(18.0, 5.0, DECK_T + 2.0, App.Vector(sx - 9.0, sy - 2.5, DECK_Z - 1.0)))
for c in cutouts:
    deck_shape = deck_shape.cut(c)

deck_obj = doc.addObject("Part::Feature", "Main_Deck")
deck_obj.Shape = deck_shape

# 2. Rocker-Bogie Arms, Motors & Wheels
wheel_shapes = []
rocker_sample, bogie_sample, wheel_sample = None, None, None

for side, sy in [("L", 1.0), ("R", -1.0)]:
    y_arm = sy * ARM_Y_OFFSET - (ARM_T / 2.0)
    p_rocker = App.Vector(ROCKER_PIVOT_XZ[0], y_arm, ROCKER_PIVOT_XZ[1])
    p_bogie = App.Vector(BOGIE_PIVOT_XZ[0], y_arm, BOGIE_PIVOT_XZ[1])
    p_wf = App.Vector(AXLE_X[0], y_arm, WHEEL_R)
    p_wm = App.Vector(AXLE_X[1], y_arm, WHEEL_R)
    p_wr = App.Vector(AXLE_X[2], y_arm, WHEEL_R)

    r_front = make_link_bar(p_wf, p_rocker, 20.0, ARM_T, 2.6)
    r_rear = make_link_bar(p_rocker, p_bogie, 20.0, ARM_T, 2.6)
    r_up = make_link_bar(p_rocker, App.Vector(ROCKER_PIVOT_XZ[0], y_arm, DECK_Z + 32.0), 16.0, ARM_T, 2.6)
    rocker_shape = r_front.fuse(r_rear).fuse(r_up)

    b_front = make_link_bar(p_wm, p_bogie, 18.0, ARM_T, 2.6)
    b_rear = make_link_bar(p_bogie, p_wr, 18.0, ARM_T, 2.6)
    bogie_shape = b_front.fuse(b_rear)

    doc.addObject("Part::Feature", f"Rocker_Arm_{side}").Shape = rocker_shape
    doc.addObject("Part::Feature", f"Bogie_Link_{side}").Shape = bogie_shape
    if rocker_sample is None:
        rocker_sample, bogie_sample = rocker_shape, bogie_shape

    piv_span = abs(ARM_Y_OFFSET - 100.0) + ARM_T
    piv_box = Part.makeBox(24.0, piv_span, 20.0, App.Vector(ROCKER_PIVOT_XZ[0] - 12.0, sy * 100.0 if sy > 0 else -(100.0 + piv_span), DECK_Z - 10.0))
    doc.addObject("Part::Feature", f"Pivot_Mount_{side}").Shape = piv_box

    for idx, wx in enumerate(AXLE_X):
        wy = sy * TRACK_HALF - (WHEEL_W / 2.0)
        w_cyl = Part.makeCylinder(WHEEL_R, WHEEL_W, App.Vector(wx, wy, WHEEL_R), App.Vector(0, 1, 0))
        hub_cut = Part.makeCylinder(2.1, WHEEL_W + 2.0, App.Vector(wx, wy - 1.0, WHEEL_R), App.Vector(0, 1, 0))
        w_shape = w_cyl.cut(hub_cut)
        doc.addObject("Part::Feature", f"Wheel_{side}_{idx}").Shape = w_shape
        wheel_shapes.append(w_shape)
        if wheel_sample is None:
            wheel_sample = w_shape

        mot = make_jga25_370(wx, sy * (ARM_Y_OFFSET + ARM_T / 2.0), sy, WHEEL_R)
        doc.addObject("Part::Feature", f"Motor_JGA25_{side}_{idx}").Shape = mot

# 3. Differential Bar
diff_bar = Part.makeBox(14.0, 2.0 * ARM_Y_OFFSET, 8.0, App.Vector(ROCKER_PIVOT_XZ[0] - 7.0, -ARM_Y_OFFSET, DECK_Z + 36.0))
diff_piv = Part.makeCylinder(8.0, 18.0, App.Vector(ROCKER_PIVOT_XZ[0], 0.0, DECK_Z + 22.0), App.Vector(0, 0, 1))
diff_shape = diff_bar.fuse(diff_piv)
doc.addObject("Part::Feature", "Differential_Bar").Shape = diff_shape

# 4. Real STEP Components (Pi 4B, ESP32, 2x SG90)
pi_path = os.path.join(COMP_DIR, "Raspberry_Pi_4B.step")
if os.path.exists(pi_path):
    pi_shape = Part.read(pi_path)
    pi_shape.rotate(App.Vector(0, 0, 0), App.Vector(1, 0, 0), 90.0)
    bb = pi_shape.BoundBox
    pi_shape.translate(App.Vector(-20.0 - bb.Center.x, 0.0 - bb.Center.y, DECK_Z + DECK_T + 8.0 - bb.ZMin))
    doc.addObject("Part::Feature", "Raspberry_Pi_4B").Shape = pi_shape

esp_path = os.path.join(COMP_DIR, "ESP32_DevKit_V1.step")
if os.path.exists(esp_path):
    esp_shape = Part.read(esp_path)
    bb = esp_shape.BoundBox
    esp_shape.translate(App.Vector(-75.0 - bb.Center.x, 55.0 - bb.Center.y, DECK_Z + DECK_T + 5.0 - bb.ZMin))
    doc.addObject("Part::Feature", "ESP32_WROOM_32").Shape = esp_shape

sg90_path = os.path.join(COMP_DIR, "Servo-sg90.step")
if os.path.exists(sg90_path):
    sg_pan = Part.read(sg90_path)
    bb = sg_pan.BoundBox
    sg_pan.translate(App.Vector(118.0 - bb.Center.x, 0.0 - bb.Center.y, DECK_Z + DECK_T - bb.ZMin))
    doc.addObject("Part::Feature", "Servo_Pan_SG90").Shape = sg_pan

    sg_tilt = Part.read(sg90_path)
    sg_tilt.rotate(App.Vector(0, 0, 0), App.Vector(0, 1, 0), 90.0)
    bb2 = sg_tilt.BoundBox
    sg_tilt.translate(App.Vector(122.0 - bb2.Center.x, 0.0 - bb2.Center.y, DECK_Z + DECK_T + 34.0 - bb2.ZMin))
    doc.addObject("Part::Feature", "Servo_Tilt_SG90").Shape = sg_tilt

# 5. BTS7960 Drivers, E-Stop, 3S 18650 Pack & 4x VL53L0X ToF
doc.addObject("Part::Feature", "BTS7960_Left").Shape = make_bts7960(75.0, 65.0, DECK_Z + DECK_T + 4.0)
doc.addObject("Part::Feature", "BTS7960_Right").Shape = make_bts7960(75.0, -65.0, DECK_Z + DECK_T + 4.0)

estop = Part.makeCylinder(15.0, 26.0, App.Vector(-112.0, 0.0, DECK_Z + DECK_T), App.Vector(0, 0, 1))
doc.addObject("Part::Feature", "EStop_Button").Shape = estop

batt = Part.makeBox(70.0, 60.0, 22.0, App.Vector(-55.0, -30.0, DECK_Z - 24.0))
doc.addObject("Part::Feature", "Battery_3S_18650").Shape = batt

for name, tx, ty in [("FL", 136.0, 85.0), ("FR", 136.0, -85.0), ("RL", -136.0, 85.0), ("RR", -136.0, -85.0)]:
    tof = Part.makeBox(6.0, 25.0, 12.0, App.Vector(tx - 3.0, ty - 12.5, DECK_Z - 14.0))
    doc.addObject("Part::Feature", f"VL53L0X_{name}").Shape = tof

doc.recompute()

min_wd = min(w.distToShape(deck_shape)[0] for w in wheel_shapes)
print(f"[CAD] Min Wheel-to-Deck clearance: {min_wd:.2f} mm")
assert min_wd > 25.0, f"Clearance violation: {min_wd}"

fcstd_path = os.path.join(CAD_DIR, "p002_chassis.FCStd")
doc.saveAs(fcstd_path)
importDXF.export([deck_obj], os.path.join(LASER_DIR, "main_deck.dxf"))

rocker_sample.exportStl(os.path.join(STL_DIR, "rocker_arm.stl"))
bogie_sample.exportStl(os.path.join(STL_DIR, "bogie_link.stl"))
diff_shape.exportStl(os.path.join(STL_DIR, "diff_bar.stl"))
wheel_sample.exportStl(os.path.join(STL_DIR, "wheel_85mm.stl"))
print("[CAD] Saved real-component assembly FCStd, DXF, and printable STLs.")
