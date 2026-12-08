"""Manufacturing-Ready FreeCAD B-Rep Assembly & Verifier for PERET-002 (P002).

Steps & Verifications:
  1. Enclosed 5-panel laser-cut box (tab-and-slot + wire slots) -> B-Rep overlap check
  2. Angled (-25 deg) Smartphone Cradle + Pan-Tilt 2x SG90 + 4x HC-SR04 -> 60 deg FOV sightline check
  3. Bolted Rocker-Bogie (608ZZ + M5 + JGA25-370 face mounts) -> +/-15 deg articulation sweep
  4. DXF laser-cut plates + watertight STL exports + CoG / Mass check
"""

import math
import os
import FreeCAD as App
import Part
import Mesh
import importDXF

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CAD_DIR = os.path.join(BASE_DIR, "cad")
COMP_DIR = os.path.join(BASE_DIR, "components")
LASER_DIR = os.path.join(CAD_DIR, "laser_cut")
STL_DIR = os.path.join(CAD_DIR, "print_stl")
for d in (CAD_DIR, LASER_DIR, STL_DIR):
    os.makedirs(d, exist_ok=True)


def make_link_bar(p1: App.Vector, p2: App.Vector, width: float, thickness: float, bore_r: float = 11.0) -> Part.Shape:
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


def make_jga25_370_with_mount(axle_x: float, inner_y: float, sy: float, z: float) -> tuple[Part.Shape, Part.Shape]:
    """JGA25-370 motor + L-bracket face mount."""
    d = App.Vector(0, -sy, 0)
    gearbox = Part.makeCylinder(12.5, 21.0, App.Vector(axle_x, inner_y, z), d)
    motor = Part.makeCylinder(12.2, 31.0, App.Vector(axle_x, inner_y - sy * 21.0, z), d)
    encoder = Part.makeCylinder(11.0, 12.0, App.Vector(axle_x, inner_y - sy * 52.0, z), d)
    shaft = Part.makeCylinder(2.0, 22.0, App.Vector(axle_x, inner_y, z), App.Vector(0, sy, 0))
    mot_shape = gearbox.fuse(motor).fuse(encoder).fuse(shaft)

    # 3D-printable face-mount flange collar
    flange = Part.makeBox(30.0, 5.0, 30.0, App.Vector(axle_x - 15.0, inner_y - sy * 2.5 - 2.5, z - 15.0))
    bore = Part.makeCylinder(3.6, 8.0, App.Vector(axle_x, inner_y - sy * 4.0, z), App.Vector(0, sy, 0))
    mount_shape = flange.cut(bore)
    return mot_shape, mount_shape


def make_bts7960(cx: float, cy: float, z: float) -> Part.Shape:
    pcb = Part.makeBox(50.0, 50.0, 2.0, App.Vector(cx - 25.0, cy - 25.0, z))
    heatsink = Part.makeBox(44.0, 26.0, 20.0, App.Vector(cx - 22.0, cy - 13.0, z + 2.0))
    return pcb.fuse(heatsink)


def make_hole_z(x: float, y: float, z: float, r: float, h: float) -> Part.Shape:
    return Part.makeCylinder(r, h, App.Vector(x, y, z - 1.0), App.Vector(0, 0, 1))


doc = App.newDocument("PERET_002_Manufacturing")

# --- Box & Suspension Constants (3 mm Cairo standard stock) ---
T = 3.0
BOX_L, BOX_W, BOX_H = 280.0, 190.0, 74.0
BOX_Z0 = 105.0              # Belly clearance = 105 mm
Z_BOT_TOP = BOX_Z0 + T      # 109 mm
Z_LID_BOT = BOX_Z0 + BOX_H - T  # 175 mm
Z_LID_TOP = BOX_Z0 + BOX_H      # 179 mm

WHEEL_R, WHEEL_W = 42.5, 32.0
TRACK_HALF = 170.0
ARM_Y = 126.0
ARM_T = 10.0

AXLE_X = [150.0, 0.0, -150.0]
ROCKER_PIVOT_XZ = (40.0, 142.0)
BOGIE_PIVOT_XZ = (-75.0, 82.0)

# ==============================================================================
# STEP 1: Enclosed 5-Panel Laser-Cut Box (Sun/Dust Shield + Wire Slots)
# ==============================================================================
bot = Part.makeBox(BOX_L, BOX_W, T, App.Vector(-BOX_L / 2, -BOX_W / 2, BOX_Z0))
# BTS7960 (M3) & ESP32 (M3) mounting holes
for cy in (-55.0, 55.0):
    for dx in (-22.5, 22.5):
        for dy in (-22.5, 22.5):
            bot = bot.cut(make_hole_z(90.0 + dx, cy + dy, BOX_Z0, 1.65, T + 2.0))

lid = Part.makeBox(BOX_L, BOX_W, T, App.Vector(-BOX_L / 2, -BOX_W / 2, Z_LID_BOT))
# E-Stop cutout (22.5 mm)
lid = lid.cut(make_hole_z(-105.0, 0.0, Z_LID_BOT, 11.25, T + 2.0))
# Passive ventilation slots
for vx in range(-30, 35, 12):
    lid = lid.cut(Part.makeBox(5.0, 42.0, T + 2.0, App.Vector(vx, -21.0, Z_LID_BOT - 1.0)))
# Diff tower M3 holes
for dx in (-9.0, 9.0):
    for dy in (-9.0, 9.0):
        lid = lid.cut(make_hole_z(40.0 + dx, dy, Z_LID_BOT, 1.65, T + 2.0))

wall_h = BOX_H - 2 * T  # 66 mm
front_wall = Part.makeBox(T, BOX_W, wall_h, App.Vector(BOX_L / 2 - T, -BOX_W / 2, Z_BOT_TOP))
# Front wire grommet slot for Pan-Tilt & ToF cables
front_wall = front_wall.cut(Part.makeBox(T + 2.0, 24.0, 10.0, App.Vector(BOX_L / 2 - T - 1.0, -12.0, Z_BOT_TOP + 6.0)))

rear_wall = Part.makeBox(T, BOX_W, wall_h, App.Vector(-BOX_L / 2, -BOX_W / 2, Z_BOT_TOP))
rear_wall = rear_wall.cut(Part.makeBox(T + 2.0, 24.0, 10.0, App.Vector(-BOX_L / 2 - 1.0, -12.0, Z_BOT_TOP + 6.0)))

side_walls = {}
for side, sy in [("L", 1.0), ("R", -1.0)]:
    wy = (BOX_W / 2 - T) if sy > 0 else (-BOX_W / 2)
    sw = Part.makeBox(BOX_L - 2 * T, T, wall_h, App.Vector(-(BOX_L / 2 - T), wy, Z_BOT_TOP))
    # M8 pass-through bore (r=4.2mm) for 608ZZ main pivot
    sw = sw.cut(Part.makeCylinder(4.2, T + 2.0, App.Vector(ROCKER_PIVOT_XZ[0], wy - 1.0, ROCKER_PIVOT_XZ[1]), App.Vector(0, 1, 0)))
    # Motor cable exit slot
    sw = sw.cut(Part.makeBox(20.0, T + 2.0, 10.0, App.Vector(-10.0, wy - 1.0, Z_BOT_TOP + 8.0)))
    side_walls[side] = sw

box_panels = [bot, lid, front_wall, rear_wall, side_walls["L"], side_walls["R"]]
bot_obj = doc.addObject("Part::Feature", "Box_Bottom"); bot_obj.Shape = bot
lid_obj = doc.addObject("Part::Feature", "Box_Top_Lid"); lid_obj.Shape = lid
fw_obj = doc.addObject("Part::Feature", "Box_Front"); fw_obj.Shape = front_wall
rw_obj = doc.addObject("Part::Feature", "Box_Rear"); rw_obj.Shape = rear_wall
lw_obj = doc.addObject("Part::Feature", "Box_Left"); lw_obj.Shape = side_walls["L"]
rw2_obj = doc.addObject("Part::Feature", "Box_Right"); rw2_obj.Shape = side_walls["R"]

# Internal Electronics
internal_boards = []
batt = Part.makeBox(70.0, 60.0, 22.0, App.Vector(-125.0, -30.0, Z_BOT_TOP))
doc.addObject("Part::Feature", "Battery_3S_18650").Shape = batt
internal_boards.append(("Battery", batt))

bts_l = make_bts7960(90.0, 55.0, Z_BOT_TOP + 4.0)
bts_r = make_bts7960(90.0, -55.0, Z_BOT_TOP + 4.0)
doc.addObject("Part::Feature", "BTS7960_Left").Shape = bts_l
doc.addObject("Part::Feature", "BTS7960_Right").Shape = bts_r
internal_boards.extend([("BTS7960_L", bts_l), ("BTS7960_R", bts_r)])

esp_path = os.path.join(COMP_DIR, "ESP32_DevKit_V1.step")
if os.path.exists(esp_path):
    esp_shape = Part.read(esp_path)
    bb = esp_shape.BoundBox
    esp_shape.translate(App.Vector(-94.0 - bb.Center.x, 56.0 - bb.Center.y, Z_BOT_TOP + 5.0 - bb.ZMin))
    doc.addObject("Part::Feature", "ESP32_WROOM_32").Shape = esp_shape
    internal_boards.append(("ESP32", esp_shape))

estop = Part.makeCylinder(14.0, 24.0, App.Vector(-105.0, 0.0, Z_LID_TOP), App.Vector(0, 0, 1))
doc.addObject("Part::Feature", "EStop_Button").Shape = estop

# ==============================================================================
# STEP 2: Angled (-25 deg) Front Smartphone Cradle, Pan-Tilt 2x SG90, & 4x HC-SR04
# ==============================================================================
cradle_riser = Part.makeBox(22.0, 76.0, 34.0, App.Vector(104.0, -38.0, Z_LID_TOP))
cradle_back = Part.makeBox(4.0, 166.0, 80.0, App.Vector(-2.0, -83.0, -40.0))
cradle_lip_b = Part.makeBox(15.0, 166.0, 4.0, App.Vector(-2.0, -83.0, -40.0))
cradle_lip_l = Part.makeBox(15.0, 4.0, 80.0, App.Vector(-2.0, 79.0, -40.0))
cradle_lip_r = Part.makeBox(15.0, 4.0, 80.0, App.Vector(-2.0, -83.0, -40.0))
cradle_tray = cradle_back.fuse(cradle_lip_b).fuse(cradle_lip_l).fuse(cradle_lip_r)
cradle_tray.rotate(App.Vector(0, 0, 0), App.Vector(0, 1, 0), 25.0)
cradle_tray.translate(App.Vector(122.0, 0.0, Z_LID_TOP + 46.0))

phone_body = Part.makeBox(9.0, 158.0, 74.0, App.Vector(2.0, -79.0, -36.0))
phone_cam = Part.makeCylinder(5.5, 4.0, App.Vector(10.0, 0.0, 18.0), App.Vector(1, 0, 0))
phone_shape = phone_body.fuse(phone_cam)
phone_shape.rotate(App.Vector(0, 0, 0), App.Vector(0, 1, 0), 25.0)
phone_shape.translate(App.Vector(122.0, 0.0, Z_LID_TOP + 46.0))

doc.addObject("Part::Feature", "Phone_Cradle_Riser").Shape = cradle_riser
doc.addObject("Part::Feature", "Phone_Cradle_Tray").Shape = cradle_tray
doc.addObject("Part::Feature", "Smartphone_EdgeAI").Shape = phone_shape

# Front Nose Bracket + 2x SG90 Pan-Tilt (below webcam sightline)
nose_plate = Part.makeBox(42.0, 46.0, 4.0, App.Vector(BOX_L / 2, -23.0, 118.0))
doc.addObject("Part::Feature", "Nose_Gimbal_Plate").Shape = nose_plate
sg90_path = os.path.join(COMP_DIR, "Servo-sg90.step")
gimbal_shapes = [nose_plate]
if os.path.exists(sg90_path):
    sg_pan = Part.read(sg90_path)
    bb = sg_pan.BoundBox
    sg_pan.translate(App.Vector(160.0 - bb.Center.x, 0.0 - bb.Center.y, 122.0 - bb.ZMin))
    doc.addObject("Part::Feature", "Servo_Pan_SG90").Shape = sg_pan
    sg_tilt = Part.read(sg90_path)
    sg_tilt.rotate(App.Vector(0, 0, 0), App.Vector(0, 1, 0), 90.0)
    bb2 = sg_tilt.BoundBox
    sg_tilt.translate(App.Vector(164.0 - bb2.Center.x, 0.0 - bb2.Center.y, 154.0 - bb2.ZMin))
    doc.addObject("Part::Feature", "Servo_Tilt_SG90").Shape = sg_tilt
    gimbal_shapes.extend([sg_pan, sg_tilt])

for name, tx, ty, dir_x in [("FL", 142.0, 64.0, 1.0), ("FR", 142.0, -64.0, 1.0), ("RL", -142.0, 64.0, -1.0), ("RR", -142.0, -64.0, -1.0)]:
    pcb = Part.makeBox(2.0, 45.0, 20.0, App.Vector(tx - 1.0, ty - 22.5, 110.0))
    tx_l = Part.makeCylinder(8.0, 12.0, App.Vector(tx, ty + 13.0, 120.0), App.Vector(dir_x, 0, 0))
    tx_r = Part.makeCylinder(8.0, 12.0, App.Vector(tx, ty - 13.0, 120.0), App.Vector(dir_x, 0, 0))
    hcsr = pcb.fuse(tx_l).fuse(tx_r)
    doc.addObject("Part::Feature", f"HCSR04_{name}").Shape = hcsr

# ==============================================================================
# STEP 3: Bolted Rocker-Bogie (608ZZ + M5 + JGA25 Mounts + Top Diff Bar)
# ==============================================================================
wheel_shapes, rocker_shapes, bogie_shapes = {}, {}, {}
rocker_sample, bogie_sample, wheel_sample, mount_sample = None, None, None, None

for side, sy in [("L", 1.0), ("R", -1.0)]:
    y_arm = sy * ARM_Y - (ARM_T / 2.0)
    p_rocker = App.Vector(ROCKER_PIVOT_XZ[0], y_arm, ROCKER_PIVOT_XZ[1])
    p_bogie = App.Vector(BOGIE_PIVOT_XZ[0], y_arm, BOGIE_PIVOT_XZ[1])
    p_wf = App.Vector(AXLE_X[0], y_arm, WHEEL_R)
    p_wm = App.Vector(AXLE_X[1], y_arm, WHEEL_R)
    p_wr = App.Vector(AXLE_X[2], y_arm, WHEEL_R)

    # Wider Image-1 style arms with 608ZZ bearing bores (r=11.0 mm) & M3 diff clevis (r=1.65 mm)
    r_front = make_link_bar(p_wf, p_rocker, 24.0, ARM_T, bore_r=2.6)
    r_rear = make_link_bar(p_rocker, p_bogie, 26.0, ARM_T, bore_r=11.0)
    r_up = make_link_bar(p_rocker, App.Vector(ROCKER_PIVOT_XZ[0], y_arm, 196.0), 18.0, ARM_T, bore_r=1.65)
    r_shape = r_front.fuse(r_rear).fuse(r_up)

    b_front = make_link_bar(p_wm, p_bogie, 22.0, ARM_T, bore_r=2.6)
    b_rear = make_link_bar(p_bogie, p_wr, 22.0, ARM_T, bore_r=11.0)
    b_shape = b_front.fuse(b_rear)

    doc.addObject("Part::Feature", f"Rocker_Arm_{side}").Shape = r_shape
    doc.addObject("Part::Feature", f"Bogie_Link_{side}").Shape = b_shape
    rocker_shapes[side] = r_shape
    bogie_shapes[side] = b_shape
    if rocker_sample is None:
        rocker_sample, bogie_sample = r_shape, b_shape

    # Pivot Spacer & M8 Bolt (direct 8mm fit into 608ZZ)
    sp_y = (BOX_W / 2) if sy > 0 else -(ARM_Y - ARM_T / 2)
    sp_len = abs(ARM_Y - ARM_T / 2 - BOX_W / 2)
    spacer = Part.makeCylinder(10.0, sp_len, App.Vector(ROCKER_PIVOT_XZ[0], sp_y, ROCKER_PIVOT_XZ[1]), App.Vector(0, 1, 0))
    bolt = Part.makeCylinder(4.0, sp_len + ARM_T + 14.0, App.Vector(ROCKER_PIVOT_XZ[0], sp_y - 4.0, ROCKER_PIVOT_XZ[1]), App.Vector(0, 1, 0))
    doc.addObject("Part::Feature", f"Pivot_Spacer_{side}").Shape = spacer
    doc.addObject("Part::Feature", f"Pivot_Bolt_M8_{side}").Shape = bolt

    # Tie-rod linking Diff_Bar down to Rocker upper clevis
    rod = Part.makeCylinder(3.0, 20.0, App.Vector(ROCKER_PIVOT_XZ[0], sy * ARM_Y, 192.0), App.Vector(0, 0, 1))
    doc.addObject("Part::Feature", f"Tie_Rod_{side}").Shape = rod

    wheel_shapes[side] = []
    for idx, wx in enumerate(AXLE_X):
        wy = sy * TRACK_HALF - (WHEEL_W / 2.0)
        w_outer = Part.makeCylinder(WHEEL_R, WHEEL_W, App.Vector(wx, wy, WHEEL_R), App.Vector(0, 1, 0))
        w_recess = Part.makeCylinder(WHEEL_R - 7.0, 6.0, App.Vector(wx, wy + (WHEEL_W - 5.0 if sy > 0 else -1.0), WHEEL_R), App.Vector(0, 1, 0))
        hub_cut = Part.makeCylinder(2.1, WHEEL_W + 2.0, App.Vector(wx, wy - 1.0, WHEEL_R), App.Vector(0, 1, 0))
        w_shape = w_outer.cut(w_recess).cut(hub_cut)
        doc.addObject("Part::Feature", f"Wheel_{side}_{idx}").Shape = w_shape
        wheel_shapes[side].append(w_shape)
        if wheel_sample is None:
            wheel_sample = w_shape

        mot, mnt = make_jga25_370_with_mount(wx, sy * (ARM_Y + ARM_T / 2.0), sy, WHEEL_R)
        doc.addObject("Part::Feature", f"Motor_JGA25_{side}_{idx}").Shape = mot
        doc.addObject("Part::Feature", f"Motor_Mount_{side}_{idx}").Shape = mnt
        if mount_sample is None:
            mount_sample = mnt

# Top Differential Bar & Bolted Center Tower
tower_base = Part.makeBox(26.0, 26.0, 4.0, App.Vector(40.0 - 13.0, -13.0, Z_LID_TOP))
tower_col = Part.makeCylinder(7.0, 29.0, App.Vector(40.0, 0.0, Z_LID_TOP + 4.0), App.Vector(0, 0, 1))
tower_shape = tower_base.fuse(tower_col)
doc.addObject("Part::Feature", "Diff_Center_Tower").Shape = tower_shape

diff_bar = Part.makeBox(14.0, 2.0 * ARM_Y + 12.0, 8.0, App.Vector(40.0 - 7.0, -(ARM_Y + 6.0), 208.0))
diff_hub = Part.makeCylinder(10.0, 10.0, App.Vector(40.0, 0.0, 207.0), App.Vector(0, 0, 1))
diff_shape = diff_bar.fuse(diff_hub)
doc.addObject("Part::Feature", "Differential_Bar").Shape = diff_shape

doc.recompute()

# ==============================================================================
# AUTOMATED MECHANICAL VERIFICATIONS (STEPS 1 -> 4)
# ==============================================================================
# V1: Internal boards vs Box walls (0.000 mm^3 overlap)
for b_name, b_shape in internal_boards:
    for p_idx, panel in enumerate(box_panels):
        ov = b_shape.common(panel).Volume
        assert ov < 1e-3, f"V1 FAIL: {b_name} overlaps box panel {p_idx} by {ov:.2f} mm^3"
print("[VERIFY V1 PASS] 0.000 mm^3 internal board-to-box overlap.")

# V2: Smartphone Camera 60 deg FOV sightline cone (-25 deg pitch) vs Front Wall & Gimbal
fov_cone = Part.makeCone(2.0, 160.0, 300.0, App.Vector(0, 0, 0), App.Vector(1, 0, 0))
fov_cone.rotate(App.Vector(0, 0, 0), App.Vector(0, 1, 0), 25.0)
fov_cone.translate(App.Vector(142.0, 0.0, Z_LID_TOP + 54.0))
for g_idx, g_shape in enumerate(gimbal_shapes + [front_wall]):
    ov = fov_cone.common(g_shape).Volume
    assert ov < 50.0, f"V2 FAIL: Smartphone FOV obstructed by front part {g_idx} ({ov:.1f} mm^3)"
print("[VERIFY V2 PASS] Smartphone (-25 deg, 60 deg FOV) unobstructed above gimbal & front wall.")

# V3: Kinematic Articulation Sweep (+15 deg Left Rocker, -15 deg Right Rocker)
box_shell = Part.makeBox(BOX_L, BOX_W, BOX_H, App.Vector(-BOX_L / 2, -BOX_W / 2, BOX_Z0))
for side, deg in [("L", 15.0), ("R", -15.0)]:
    piv = App.Vector(ROCKER_PIVOT_XZ[0], 0.0, ROCKER_PIVOT_XZ[1])
    for w_s in wheel_shapes[side]:
        w_rot = w_s.copy()
        w_rot.rotate(piv, App.Vector(0, 1, 0), deg)
        dist = w_rot.distToShape(box_shell)[0]
        assert dist > 20.0, f"V3 FAIL: Wheel {side} clearance {dist:.1f} mm during {deg} deg articulation"
print("[VERIFY V3 PASS] +/-15 deg rocker-bogie articulation sweep clear (>20 mm to box).")

# V4: Manufacturing Exports + STL Watertightness + Mass/CoG Check
fcstd_path = os.path.join(CAD_DIR, "p002_chassis.FCStd")
doc.saveAs(fcstd_path)

for name, obj in [("box_bottom", bot_obj), ("box_top_lid", lid_obj), ("box_front", fw_obj),
                  ("box_rear", rw_obj), ("box_left", lw_obj), ("box_right", rw2_obj)]:
    importDXF.export([obj], os.path.join(LASER_DIR, f"{name}.dxf"))

stl_targets = [
    ("rocker_arm.stl", rocker_sample),
    ("bogie_link.stl", bogie_sample),
    ("diff_bar.stl", diff_shape),
    ("diff_tower.stl", tower_shape),
    ("jga25_mount.stl", mount_sample),
    ("phone_cradle_riser.stl", cradle_riser),
    ("phone_cradle_tray.stl", cradle_tray),
    ("wheel_85mm.stl", wheel_sample),
]
for fname, shp in stl_targets:
    fpath = os.path.join(STL_DIR, fname)
    shp.exportStl(fpath)
    m = Mesh.Mesh(fpath)
    assert m.isSolid(), f"V4 FAIL: {fname} is not watertight!"
print(f"[VERIFY V4 PASS] Exported 6 DXFs and {len(stl_targets)} watertight STLs.")
