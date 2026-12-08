"""Build standalone 6-slide P002_Addition_Slides.pptx matching the team's Agri-Green theme."""

import os
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
VIEWS_DIR = os.path.join(BASE_DIR, "cad_views")
OUT_PPTX = os.path.join(BASE_DIR, "P002_Addition_Slides.pptx")

# Exact Agri-Green palette from Autonomous_Rover_Presentation_Formatted (1).pptx
C_FOREST = RGBColor(0x19, 0x42, 0x09)
C_DARK   = RGBColor(0x1E, 0x2E, 0x18)
C_SAGE   = RGBColor(0x9B, 0xC4, 0x87)
C_MINT   = RGBColor(0xD9, 0xEC, 0xCF)
C_BG     = RGBColor(0xF6, 0xFA, 0xF4)
C_WHITE  = RGBColor(0xFF, 0xFF, 0xFF)
C_MUTED  = RGBColor(0x4B, 0x55, 0x63)

prs = Presentation()
prs.slide_width = Inches(20.0)
prs.slide_height = Inches(11.25)
BLANK = prs.slide_layouts[6]


def add_header(slide, kicker: str, title: str, subtitle: str):
    bg = slide.background.fill
    bg.solid()
    bg.fore_color.rgb = C_BG

    # Top forest bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(20.0), Inches(0.18))
    bar.fill.solid(); bar.fill.fore_color.rgb = C_FOREST; bar.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.9), Inches(0.45), Inches(18.2), Inches(1.4))
    tf = tb.text_frame; tf.word_wrap = True
    p0 = tf.paragraphs[0]
    r0 = p0.add_run(); r0.text = kicker.upper()
    r0.font.name = "Abadi"; r0.font.size = Pt(14); r0.font.bold = True; r0.font.color.rgb = C_FOREST

    p1 = tf.add_paragraph()
    r1 = p1.add_run(); r1.text = title
    r1.font.name = "Abadi"; r1.font.size = Pt(34); r1.font.bold = True; r1.font.color.rgb = C_DARK

    p2 = tf.add_paragraph()
    r2 = p2.add_run(); r2.text = subtitle
    r2.font.name = "Abadi"; r2.font.size = Pt(17); r2.font.color.rgb = C_MUTED


def add_card(slide, x, y, w, h, title, bullets, header_bg=C_FOREST, body_bg=C_WHITE):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    card.adjustments[0] = 0.04
    card.fill.solid(); card.fill.fore_color.rgb = body_bg
    card.line.color.rgb = C_SAGE; card.line.width = Pt(1.5)

    hdr = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x + 0.08), Inches(y + 0.08), Inches(w - 0.16), Inches(0.58))
    hdr.fill.solid(); hdr.fill.fore_color.rgb = header_bg; hdr.line.fill.background()
    htf = hdr.text_frame
    hp = htf.paragraphs[0]; hp.alignment = PP_ALIGN.LEFT
    hr = hp.add_run(); hr.text = "  " + title
    hr.font.name = "Abadi"; hr.font.size = Pt(18); hr.font.bold = True; hr.font.color.rgb = C_WHITE

    btb = slide.shapes.add_textbox(Inches(x + 0.25), Inches(y + 0.78), Inches(w - 0.5), Inches(h - 0.9))
    btf = btb.text_frame; btf.word_wrap = True
    for idx, b in enumerate(bullets):
        p = btf.paragraphs[0] if idx == 0 else btf.add_paragraph()
        p.space_after = Pt(8)
        r = p.add_run(); r.text = "• " + b
        r.font.name = "Abadi"; r.font.size = Pt(15.5); r.font.color.rgb = C_DARK


def add_footer(slide, num: int):
    tb = slide.shapes.add_textbox(Inches(0.9), Inches(10.65), Inches(18.2), Inches(0.4))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    r = p.add_run(); r.text = f"PERET-002 (P002)  •  Autonomous Agricultural Rover  |  Addition Slide {num} of 6"
    r.font.name = "Abadi"; r.font.size = Pt(12); r.font.color.rgb = C_MUTED


# ==============================================================================
# SLIDE 1: 4-Layer Split-Compute & Offline IoT Architecture
# ==============================================================================
s1 = prs.slides.add_slide(BLANK)
add_header(s1, "System Architecture  •  Software & IoT",
           "4-Layer Split-Compute & Offline IoT Architecture",
           "Deterministic separation between real-time motor control, Edge AI/ROS 2, offline MQTT, and React UI")

layers = [
    ("Layer 1: Real-Time MCU", "ESP32 WROOM-32", [
        "50 Hz differential-drive PID + quadrature encoders",
        "Reads 4× VL53L0X (via TCA9548A) & MPU6050 IMU",
        "Drives 2× BTS7960 + 2× SG90 Pan-Tilt + LED/Buzzer",
        "200 ms serial watchdog & <200 mm hard-stop reflex",
    ], C_FOREST),
    ("Layer 2: Edge Compute", "Raspberry Pi 4 (ROS 2 Humble)", [
        "Ubuntu 22.04 Server Headless + zram (2 GB RAM safe)",
        "vision_yolo_node: YOLOv8n 320×320 ONNX INT8 (≥5 FPS)",
        "mission_fsm_node: Single FSM authority + 5 s cooldown",
        "Dedicated 25 Hz heartbeat thread (CRC-16/CCITT-FALSE)",
    ], C_DARK),
    ("Layer 3: Offline Backend", "Pi 4 AP + Mosquitto + SQLite", [
        "Self-contained WPA2 Wi-Fi AP (PERET-002-AP) — zero internet",
        "Mosquitto MQTT broker: TCP :1883 & WebSockets :9001",
        "FastAPI + SQLite (WAL mode) Store-and-Forward",
        "Per-table /api/sync cursors + MJPEG /video_feed",
    ], C_FOREST),
    ("Layer 4: Operator HUD", "React (Vite + Tailwind)", [
        "Live annotated /video_feed with YOLOv8n bounding boxes",
        "LWT availability badge (ONLINE/OFFLINE) & FSM pill",
        "Virtual D-Pad teleop (500 ms Pi safety timeout)",
        "QoS 2 Emergency Stop, Reset Fault & Synced Log",
    ], C_DARK),
]
for i, (t1, sub, bul, col) in enumerate(layers):
    x = 0.9 + i * 4.65
    add_card(s1, x, 2.25, 4.35, 7.6, f"{t1}\n", [sub] + bul, header_bg=col)
    if i < 3:
        arr = s1.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x + 4.38), Inches(5.7), Inches(0.24), Inches(0.45))
        arr.fill.solid(); arr.fill.fore_color.rgb = C_SAGE; arr.line.fill.background()
add_footer(s1, 1)

# ==============================================================================
# SLIDE 2: Power Distribution, Isolation & Safety Interlocks
# ==============================================================================
s2 = prs.slides.add_slide(BLANK)
add_header(s2, "Electrical & Safety  •  Power Isolation",
           "Power Distribution, Isolation & Safety Interlocks",
           "Protecting the Raspberry Pi 4 from motor/servo brownouts and guaranteeing fail-safe halts")

add_card(s2, 0.9, 2.25, 8.8, 4.0, "Isolated Dual-5V Power Tree", [
    "Source: 12V 3S 18650 Li-ion pack + BMS -> Main Inline Fuse (before all branches).",
    "Motor Branch: Main Fuse -> 12V DC E-Stop Relay -> Left & Right BTS7960.",
    "Buck #1 (5V 3A+): Dedicated strictly to Raspberry Pi 4 + Fan + USB Webcam.",
    "Buck #2 (5V): Isolated rail for ESP32 VIN + 2× SG90 Pan-Tilt servos.",
    "Data-Only USB Cable: 5V VBUS cut so Pi never back-powers Buck #2.",
], header_bg=C_FOREST)

add_card(s2, 10.2, 2.25, 8.9, 4.0, "4-Layer Hardware & Software Watchdogs", [
    "Hardware E-Stop (GPIO39): Physical mushroom switch cuts 12V motor relay.",
    "200 ms Serial Watchdog: ESP32 latches ESTOP_FAULT if Pi heartbeat drops.",
    "500 ms UI Teleop Timeout: Pi zeroes /cmd_vel if laptop disconnects mid-drive.",
    ">25° Tilt Interlock: MPU6050 pitch/roll >25° cuts BTS7960 EN=0.",
    "<200 mm Reflex Stop: Local ESP32 ToF hard-stop independent of Pi CPU load.",
], header_bg=C_DARK)

add_card(s2, 0.9, 6.55, 18.2, 3.3, "Strapping-Safe ESP32 (WROOM-32) Pinout & Signal Conditioning", [
    "Avoids all boot/strapping pins (GPIO 0, 2, 12, 15) and boot-glitch pins (GPIO 14, 5).",
    "Battery Voltage ADC (GPIO36/VP): 30kΩ / 10kΩ divider maps 12.6V max -> 3.15V safe ADC.",
    "Encoders (GPIO34/35 & 16/17): 3.3V-safe level shifting + 10kΩ pull-ups on input-only pins.",
    "I2C Bus (GPIO21/22): MPU6050 (0x68) + TCA9548A (0x70) isolating 4× VL53L0X (fl, fr, rl, rr).",
], header_bg=C_FOREST, body_bg=C_MINT)
add_footer(s2, 2)

# ==============================================================================
# SLIDE 3: 6WD Rocker-Bogie Mechanical Design (FreeCAD 26.3)
# ==============================================================================
s3 = prs.slides.add_slide(BLANK)
add_header(s3, "Mechanical Engineering  •  FreeCAD 26.3",
           "6WD Rocker-Bogie & Enclosed Chassis Design",
           "Sun/dust protection, internal wire management, -25° Webcam mast, and Cairo-ready M3/M8 fasteners")

s3.shapes.add_picture(os.path.join(VIEWS_DIR, "p002_labeled_architecture.png"), Inches(0.9), Inches(2.15), width=Inches(11.3))
s3.shapes.add_picture(os.path.join(VIEWS_DIR, "p002_open_lid.png"), Inches(12.5), Inches(2.15), width=Inches(6.6))

add_card(s3, 12.5, 6.05, 6.6, 3.85, "Manufacturing & Fastener Baseline", [
    "3 mm Cairo MDF/Plywood 5-panel box + Smoked Acrylic vented lid (105 mm clearance).",
    "Compact 300 × 340 mm footprint + Ø85 mm wheels (2.5×+ JGA25-370 turn torque).",
    "608ZZ bearings + M8×45 mm Nyloc bolts on 4 main pivots; M3 everywhere else.",
    "Front -25° USB Webcam mast clears Pan-Tilt gimbal; 4× VL53L0X corner mounts.",
], header_bg=C_FOREST)
add_footer(s3, 3)

# ==============================================================================
# SLIDE 4: Uneven-Terrain Kinematics & CAD Verification (V1-V4)
# ==============================================================================
s4 = prs.slides.add_slide(BLANK)
add_header(s4, "Mechanical Verification  •  Kinematics & Simulation",
           "Uneven-Terrain Kinematics & Automated Checks (V1–V4)",
           "Continuous asymmetric wave simulation proving differential-bar pitch stabilization")

s4.shapes.add_picture(os.path.join(VIEWS_DIR, "p002_terrain_sim.gif"), Inches(0.9), Inches(2.2), width=Inches(10.8))

add_card(s4, 12.0, 2.2, 7.1, 3.55, "Why the Differential Bar Matters", [
    "Without it, the body flops freely on the main pivot pins.",
    "Bolted Diff_Center_Tower + Tie-Rods enforce:  θ_body = ½ (θ_L + θ_R).",
    "36-frame continuous wave (36 mm asymmetric hills, 180° L/R phase):",
    "Peak Rocker Pitch: 5.78°  ->  Peak Body/Camera Pitch: 0.34°.",
], header_bg=C_DARK)

add_card(s4, 12.0, 6.0, 7.1, 3.9, "Automated FreeCAD B-Rep Checks (V1–V4)", [
    "V1 (Enclosure Fit): 0.000 mm³ overlap between boards and box walls.",
    "V2 (Webcam Sightline): 60° FOV at -25° unobstructed above gimbal.",
    "V3 (Articulation Sweep): ±15° rocker sweep keeps >20 mm clearance.",
    "V4 (Fabrication Files): 6× 3 mm DXFs + 7× watertight STLs exported.",
], header_bg=C_FOREST, body_bg=C_MINT)
add_footer(s4, 4)

# ==============================================================================
# SLIDE 5: Offline MQTT IoT & React Operator Dashboard
# ==============================================================================
s5 = prs.slides.add_slide(BLANK)
add_header(s5, "IoT & Operator Interface  •  Offline Resilience",
           "Offline MQTT IoT & React Operator Dashboard",
           "Built for university halls with blocked Wi-Fi/cellular—zero cloud dependency")

add_card(s5, 0.9, 2.25, 8.8, 7.6, "IoT Architecture (Mosquitto + SQLite WAL)", [
    "Self-Hosted Network: Pi 4 runs WPA2 hotspot (PERET-002-AP, 192.168.4.1).",
    "QoS Differentiation: QoS 0 (10 Hz motion/ToF) · QoS 1 (modes/events) · QoS 2 (E-Stop/Reset).",
    "Last Will & Testament (LWT): Instant 'offline' alert on peret002/status/availability.",
    "Retained Device Shadow: peret002/state/shadow restores UI state on page refresh.",
    "Store-and-Forward: SQLite (WAL mode) logs all events during disconnects; React backfills via per-table /api/sync cursors.",
], header_bg=C_FOREST)

add_card(s5, 10.2, 2.25, 8.9, 7.6, "React Operator HUD (Vite + Tailwind + mqtt.js)", [
    "Top Status Bar: LWT rover availability badge, FSM state pill, Battery Voltage, Reset Fault & oversized QoS 2 Emergency Stop.",
    "Live Vision Panel: MJPEG /video_feed with real-time YOLOv8n bounding boxes & target LED status.",
    "Control & Telemetry: Mode switcher (IDLE, MANUAL_TELEOP, AUTO_PATROL), D-Pad teleop, velocity (v, ω), and 4× VL53L0X bars.",
    "Synced Intervention Log: Live MQTT events merged seamlessly with SQLite /api/sync history.",
], header_bg=C_DARK)
add_footer(s5, 5)

# ==============================================================================
# SLIDE 6: Egypt Priced BOM & Verified Pre-Hardware Progress
# ==============================================================================
s6 = prs.slides.add_slide(BLANK)
add_header(s6, "Project Readiness  •  Budget & Verification",
           "Egypt Priced BOM & Verified Pre-Hardware Progress",
           "Local Cairo retail pricing and software/CAD checks already passing ahead of hardware assembly")

add_card(s6, 0.9, 2.25, 8.8, 7.6, "Cairo Retail BOM Summary (~14.3k–15.2k EGP)", [
    "Already Owned (0 EGP): ESP32 WROOM-32, subset encoder motors, 18650 cells.",
    "Compute & Vision: Raspberry Pi 4 + Fan (~8,000 EGP) + USB Webcam (~450 EGP).",
    "Mobility & Drivers: 6× JGA25-370 (~1.2k–1.8k) + 2× BTS7960 (~950) + Wheels (~500).",
    "Sensors & Payload: 4× VL53L0X + TCA9548A (~1,830) + MPU6050 (~150) + Pan-Tilt (~300).",
    "Fabrication & Power: 3 mm MDF/Acrylic + PETG (~550) + BMS/Bucks/E-Stop (~610).",
], header_bg=C_DARK)

add_card(s6, 10.2, 2.25, 8.9, 7.6, "Verified Pre-Hardware Evidence (Passing Now)", [
    "Backend & SQLite Sync (pytest): 1/1 passed (/api/health + per-table /api/sync).",
    "ROS 2 Core FSM & CRC-16 (pytest): 3/3 passed (0x29B1 parity, 5 s cooldown, 500 ms timeout).",
    "ESP32 Firmware Host Suite (g++ -Werror): Passed TEST-01, 03, 11, 12, 14.",
    "React Operator HUD (vite build): Production bundle built cleanly (zero errors).",
    "Live SIL E2E (Mosquitto + FastAPI + Mock Rover): Verified live MQTT & SQLite ingestion.",
    "FreeCAD 26.3 CAD & Terrain Sim: V1–V4 passed + 36-frame continuous wave verified.",
], header_bg=C_FOREST, body_bg=C_MINT)
add_footer(s6, 6)

prs.save(OUT_PPTX)
print(f"Saved {OUT_PPTX} ({len(prs.slides)} slides)")
