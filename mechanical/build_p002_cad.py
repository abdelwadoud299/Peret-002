"""Parametric FreeCAD B-Rep generator & clearance verifier for PERET-002 (P002) 6WD Rocker-Bogie."""

import os
import FreeCAD as App
import Part

OUT_DIR = os.path.join(os.path.dirname(__file__), "cad")
os.makedirs(OUT_DIR, exist_ok=True)

doc = App.newDocument("PERET_002_Chassis")

# Key dimensions (mm)
DECK_L, DECK_W, DECK_T = 280.0, 200.0, 4.0
DECK_Z = 75.0
TRACK_HALF = 170.0
WHEEL_R, WHEEL_W = 42.5, 32.0
AXLE_X = [-150.0, 0.0, 150.0]

parts = []

# 1. Main Laser-Cut Deck
deck = doc.addObject("Part::Feature", "Main_Deck")
deck.Shape = Part.makeBox(DECK_L, DECK_W, DECK_T, App.Vector(-DECK_L / 2, -DECK_W / 2, DECK_Z))
parts.append(deck.Shape)

# 2. Electronics Bay (Pi 4 + ESP32 + 3S 18650)
ebay = doc.addObject("Part::Feature", "Electronics_Bay")
ebay.Shape = Part.makeBox(200.0, 140.0, 65.0, App.Vector(-100.0, -70.0, DECK_Z + DECK_T))
parts.append(ebay.Shape)

# 3. 6x Wheels + JGA25-370 Motors
wheels = []
for side_name, sy in [("L", 1.0), ("R", -1.0)]:
    wy = sy * TRACK_HALF - (WHEEL_W / 2.0 if sy > 0 else WHEEL_W / 2.0)
    for idx, wx in enumerate(AXLE_X):
        w_obj = doc.addObject("Part::Feature", f"Wheel_{side_name}_{idx}")
        cyl = Part.makeCylinder(
            WHEEL_R, WHEEL_W,
            App.Vector(wx, sy * TRACK_HALF - (WHEEL_W / 2.0), WHEEL_R),
            App.Vector(0, 1, 0),
        )
        w_obj.Shape = cyl
        wheels.append(w_obj.Shape)
        parts.append(cyl)

    # Rocker & Bogie Link Bars
    rocker = doc.addObject("Part::Feature", f"Rocker_Arm_{side_name}")
    r_y = sy * (TRACK_HALF - 30.0) - 6.0
    rocker.Shape = Part.makeBox(160.0, 12.0, 14.0, App.Vector(-5.0, r_y, WHEEL_R + 10.0))
    parts.append(rocker.Shape)

    bogie = doc.addObject("Part::Feature", f"Bogie_Link_{side_name}")
    bogie.Shape = Part.makeBox(165.0, 12.0, 14.0, App.Vector(-155.0, r_y, WHEEL_R + 10.0))
    parts.append(bogie.Shape)

# 4. Front Pan-Tilt + Webcam Mast
gimbal = doc.addObject("Part::Feature", "PanTilt_Gimbal")
gimbal.Shape = Part.makeBox(45.0, 45.0, 55.0, App.Vector(DECK_L / 2 - 45.0, -22.5, DECK_Z + DECK_T))
parts.append(gimbal.Shape)

doc.recompute()

# Verify zero wheel-to-deck overlap
min_wheel_deck_dist = min(w.distToShape(deck.Shape)[0] for w in wheels)
print(f"[CAD] Min Wheel-to-Deck clearance: {min_wheel_deck_dist:.2f} mm")
assert min_wheel_deck_dist > 20.0, "Wheel-to-Deck clearance too small!"

compound = Part.makeCompound(parts)
step_path = os.path.join(OUT_DIR, "p002_chassis.step")
stl_path = os.path.join(OUT_DIR, "p002_chassis.stl")
compound.exportStep(step_path)
compound.exportStl(stl_path)
print(f"[CAD] Exported STEP ({os.path.getsize(step_path)} B) and STL ({os.path.getsize(stl_path)} B)")
