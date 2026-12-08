#!/usr/bin/env python3
"""
Builds clean, minimal-text, professor-ready Agenda-Chunk slide decks for PERET-002:
  - P002_Mechanical_Chunk.pptx (3 focused slides)
  - P002_UI_Software_Chunk.pptx (7 focused slides)
Matches the team deck's 20.0" x 11.25" widescreen dimensions and Agri-Green palette.
"""

from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parent.parent
CAD_VIEWS = BASE_DIR / "cad_views"
CAD_DIR = ROOT_DIR / "mechanical" / "cad"
DIAG_DIR = BASE_DIR / "diagrams"

OUT_MECH = BASE_DIR / "P002_Mechanical_Chunk.pptx"
OUT_UI = BASE_DIR / "P002_UI_Software_Chunk.pptx"

# Agri-Green Palette (clean white canvas, minimal tinting)
C_FOREST = RGBColor(0x19, 0x42, 0x09)
C_DARK = RGBColor(0x1E, 0x2E, 0x18)
C_SAGE = RGBColor(0x9B, 0xC4, 0x87)
C_MINT = RGBColor(0xE8, 0xF3, 0xE2)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_MUTED = RGBColor(0x4B, 0x55, 0x63)
C_LINE = RGBColor(0xD1, 0xD5, 0xDB)
C_PASS_BG = RGBColor(0xDC, 0xFC, 0xE7)
C_PASS_TXT = RGBColor(0x16, 0x65, 0x34)


def set_bg(slide, color=C_WHITE):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_header(slide, title_text, section_label):
    bar = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(20.0), Inches(0.12)
    )
    bar.fill.solid()
    bar.fill.fore_color.rgb = C_FOREST
    bar.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.65), Inches(0.32), Inches(14.8), Inches(0.85))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = 0
    p = tf.paragraphs[0]
    p.text = title_text
    p.font.name = "Calibri"
    p.font.size = Pt(34)
    p.font.bold = True
    p.font.color.rgb = C_FOREST

    sb = slide.shapes.add_textbox(Inches(15.6), Inches(0.45), Inches(3.75), Inches(0.5))
    stf = sb.text_frame
    stf.margin_right = stf.margin_top = 0
    sp = stf.paragraphs[0]
    sp.text = section_label
    sp.alignment = PP_ALIGN.RIGHT
    sp.font.name = "Calibri"
    sp.font.size = Pt(16)
    sp.font.bold = True
    sp.font.color.rgb = C_MUTED

    line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.65), Inches(1.22), Inches(18.7), Inches(0.025)
    )
    line.fill.solid()
    line.fill.fore_color.rgb = C_SAGE
    line.line.fill.background()


def add_footer(slide, slide_num, total, chunk_label):
    tb = slide.shapes.add_textbox(Inches(0.65), Inches(10.72), Inches(14.0), Inches(0.35))
    tf = tb.text_frame
    tf.margin_left = tf.margin_top = 0
    p = tf.paragraphs[0]
    p.text = f"PERET-002  |  {chunk_label}"
    p.font.name = "Calibri"
    p.font.size = Pt(13)
    p.font.color.rgb = C_MUTED

    nb = slide.shapes.add_textbox(Inches(17.5), Inches(10.72), Inches(1.85), Inches(0.35))
    ntf = nb.text_frame
    ntf.margin_right = ntf.margin_top = 0
    np = ntf.paragraphs[0]
    np.text = f"{slide_num} / {total}"
    np.alignment = PP_ALIGN.RIGHT
    np.font.name = "Calibri"
    np.font.size = Pt(13)
    np.font.bold = True
    np.font.color.rgb = C_FOREST


def add_box(slide, left, top, width, height, fill_color=C_WHITE, border_color=C_LINE):
    box = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    box.fill.solid()
    box.fill.fore_color.rgb = fill_color
    if border_color is not None:
        box.line.color.rgb = border_color
        box.line.width = Pt(1.25)
    else:
        box.line.fill.background()
    return box


def add_contained_picture(slide, img_path: Path, box_l, box_t, box_w, box_h, pad=0.12):
    with Image.open(img_path) as im:
        iw, ih = im.size
    avail_w = box_w - 2 * pad
    avail_h = box_h - 2 * pad
    scale = min(avail_w / iw, avail_h / ih)
    draw_w = iw * scale
    draw_h = ih * scale
    x = box_l + (box_w - draw_w) / 2.0
    y = box_t + (box_h - draw_h) / 2.0
    return slide.shapes.add_picture(str(img_path), Inches(x), Inches(y), Inches(draw_w), Inches(draw_h))


def add_short_tag(slide, left, top, width, height, title, sub="", fill_color=C_MINT):
    add_box(slide, left, top, width, height, fill_color=fill_color, border_color=C_SAGE)
    tb = slide.shapes.add_textbox(Inches(left + 0.2), Inches(top + 0.12), Inches(width - 0.4), Inches(height - 0.24))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p0 = tf.paragraphs[0]
    p0.text = title
    p0.font.name = "Calibri"
    p0.font.size = Pt(20)
    p0.font.bold = True
    p0.font.color.rgb = C_FOREST
    if sub:
        p1 = tf.add_paragraph()
        p1.text = sub
        p1.font.name = "Calibri"
        p1.font.size = Pt(15)
        p1.font.color.rgb = C_DARK


# ==============================================================================
# MECHANICAL DESIGN CHUNK (4 Focused Slides)
# ==============================================================================
def build_mechanical_chunk():
    prs = Presentation()
    prs.slide_width = Inches(20.0)
    prs.slide_height = Inches(11.25)

    # M1: DWG-01 Engineering Drawing
    s1 = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s1)
    add_header(s1, "6WD Rocker-Bogie — Engineering Drawing (DWG-01)", "MECHANICAL  1 / 3")
    add_contained_picture(s1, CAD_VIEWS / "p002_dwg01_blueprint.png", 0.65, 1.38, 18.70, 7.85, pad=0.05)
    for idx, (t, sub) in enumerate([
        ("3 mm MDF / Acrylic", "Laser-cut enclosure & links"),
        ("105 mm Clearance", "608ZZ bearings + M8/M3"),
        ("372 × 385 mm", "Outer track × length"),
    ]):
        add_short_tag(s1, 0.65 + idx * 6.32, 9.42, 6.06, 1.08, t, sub)
    add_footer(s1, 1, 3, "Mechanical Design")

    # M2: Subsystem Layout & Integration
    s2 = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s2)
    add_header(s2, "Subsystem Layout & Sensor Integration", "MECHANICAL  2 / 3")
    add_box(s2, 0.65, 1.50, 13.40, 8.95, fill_color=C_WHITE, border_color=C_LINE)
    add_contained_picture(s2, CAD_VIEWS / "p002_labeled_architecture.png", 0.65, 1.50, 13.40, 8.95, pad=0.14)
    for idx, (t, sub, bg) in enumerate([
        ("-25° Smartphone Cradle", "Unobstructed 60° ground FOV", C_MINT),
        ("4× HC-SR04 Ultrasonic", "FL, FR, RL, RR corner mounts", C_WHITE),
        ("2-DOF SG90 Gimbal", "Front pan-tilt target indicator", C_MINT),
        ("Internal Enclosure", "ESP32 + 2× BTS7960 + 3S 18650", C_WHITE),
    ]):
        add_short_tag(s2, 14.35, 1.50 + idx * 2.30, 5.00, 2.05, t, sub, fill_color=bg)
    add_footer(s2, 2, 3, "Mechanical Design")

    # M3: Uneven-Terrain Kinematics
    s3 = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s3)
    add_header(s3, "Uneven-Terrain Kinematics (50 mm Step Test)", "MECHANICAL  3 / 3")
    add_box(s3, 0.65, 1.50, 12.60, 8.95, fill_color=C_WHITE, border_color=C_LINE)
    add_contained_picture(s3, CAD_VIEWS / "p002_terrain_sim.gif", 0.65, 1.50, 12.60, 8.95, pad=0.14)

    add_box(s3, 13.55, 1.50, 5.80, 4.65, fill_color=C_FOREST, border_color=None)
    tb = s3.shapes.add_textbox(Inches(13.85), Inches(2.05), Inches(5.20), Inches(3.60))
    tf = tb.text_frame
    tf.word_wrap = True
    p0 = tf.paragraphs[0]
    p0.text = "CHASSIS PITCH REDUCTION"
    p0.alignment = PP_ALIGN.CENTER
    p0.font.name = "Calibri"
    p0.font.size = Pt(16)
    p0.font.bold = True
    p0.font.color.rgb = C_SAGE

    p1 = tf.add_paragraph()
    p1.text = "94%"
    p1.alignment = PP_ALIGN.CENTER
    p1.font.name = "Calibri"
    p1.font.size = Pt(82)
    p1.font.bold = True
    p1.font.color.rgb = C_WHITE

    p2 = tf.add_paragraph()
    p2.text = "5.78°  →  0.34°"
    p2.alignment = PP_ALIGN.CENTER
    p2.font.name = "Calibri"
    p2.font.size = Pt(32)
    p2.font.bold = True
    p2.font.color.rgb = C_MINT

    add_short_tag(s3, 13.55, 6.45, 5.80, 1.85, "Differential Pitch Bar", "Equalizes left/right rocker angles", C_MINT)
    add_short_tag(s3, 13.55, 8.60, 5.80, 1.85, "Stable Camera Horizon", "Keeps weed detection aligned", C_WHITE)
    add_footer(s3, 3, 3, "Mechanical Design")

    prs.save(str(OUT_MECH))
    print(f"Saved {OUT_MECH} ({OUT_MECH.stat().st_size:,} bytes)")


# ==============================================================================
# UI, SOFTWARE & BOM CHUNK (7 Focused Slides)
# ==============================================================================
def build_ui_software_chunk():
    prs = Presentation()
    prs.slide_width = Inches(20.0)
    prs.slide_height = Inches(11.25)

    # U1: System & Software Architecture
    s1 = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s1)
    add_header(s1, "System & Software Architecture", "UI & SOFTWARE  1 / 7")
    add_box(s1, 0.65, 1.50, 13.00, 8.95, fill_color=C_WHITE, border_color=C_LINE)
    add_contained_picture(s1, DIAG_DIR / "p002_ros2_arch.png", 0.65, 1.50, 13.00, 8.95, pad=0.14)
    for idx, (t, sub, bg) in enumerate([
        ("Layer 1: ESP32 MCU", "50 Hz motor PID + 4× HC-SR04", C_MINT),
        ("Layer 2: Smartphone", "Camera + YOLOv8n + ROS 2", C_WHITE),
        ("Layer 3: Backend", "Mosquitto MQTT + FastAPI", C_MINT),
        ("Layer 4: Web UI", "React live video & teleop", C_WHITE),
    ]):
        add_short_tag(s1, 13.95, 1.50 + idx * 2.30, 5.40, 2.05, t, sub, fill_color=bg)
    add_footer(s1, 1, 7, "UI & Software")

    # U2: Simplified Safety State Machine (FSM)
    s2 = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s2)
    add_header(s2, "Safety State Machine (FSM)", "UI & SOFTWARE  2 / 7")
    add_box(s2, 0.65, 1.50, 13.00, 8.95, fill_color=C_WHITE, border_color=C_LINE)
    add_contained_picture(s2, DIAG_DIR / "p002_fsm_state.png", 0.65, 1.50, 13.00, 8.95, pad=0.18)
    for idx, (val, desc) in enumerate([
        ("200 ms", "Command watchdog stop"),
        ("500 ms", "MQTT disconnect halt"),
        ("> 25°", "MPU6050 tilt cutoff"),
        ("< 200 mm", "HC-SR04 obstacle stop"),
    ]):
        add_short_tag(s2, 13.95, 1.50 + idx * 2.30, 5.40, 2.05, val, desc, fill_color=C_MINT if idx % 2 == 0 else C_WHITE)
    add_footer(s2, 2, 7, "UI & Software")

    # U3: Power Distribution
    s3 = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s3)
    add_header(s3, "Power Distribution & Hardware Protection", "UI & SOFTWARE  3 / 7")

    add_box(s3, 0.85, 2.50, 4.40, 6.40, fill_color=C_FOREST, border_color=None)
    stb = s3.shapes.add_textbox(Inches(1.10), Inches(3.80), Inches(3.90), Inches(3.80))
    stf = stb.text_frame
    stf.word_wrap = True
    sp0 = stf.paragraphs[0]
    sp0.text = "3S 11.1V LiPo\n(18650 Pack)"
    sp0.alignment = PP_ALIGN.CENTER
    sp0.font.name = "Calibri"
    sp0.font.size = Pt(34)
    sp0.font.bold = True
    sp0.font.color.rgb = C_WHITE
    sp1 = stf.add_paragraph()
    sp1.text = "\n3S BMS  •  Inline Fuse\nHardware E-Stop Relay"
    sp1.alignment = PP_ALIGN.CENTER
    sp1.font.name = "Calibri"
    sp1.font.size = Pt(20)
    sp1.font.color.rgb = C_MINT

    rails = [
        ("11.1V Direct Drive Rail", "2× BTS7960 43A H-Bridge  →  6× JGA25-370 Motors", C_MINT),
        ("5V / 3A Regulated Buck", "ESP32 WROOM-32  +  4× HC-SR04  +  2× SG90 Servos", C_WHITE),
        ("Smartphone Battery", "Dedicated internal power  →  Zero motor brownout risk", C_MINT),
    ]
    for idx, (r_title, r_sub, r_bg) in enumerate(rails):
        ry = 2.50 + idx * 2.28
        arr = s3.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(5.60), Inches(ry + 0.65), Inches(0.85), Inches(0.55))
        arr.fill.solid()
        arr.fill.fore_color.rgb = C_FOREST
        arr.line.fill.background()
        add_short_tag(s3, 6.80, ry, 12.35, 1.85, r_title, r_sub, fill_color=r_bg)
    add_footer(s3, 3, 7, "UI & Software")

    # U4: Web UI Screen 1 — Autonomous Patrol & Weed Detection
    s4 = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s4)
    add_header(s4, "Web UI: Autonomous Patrol & Weed Detection", "UI & SOFTWARE  4 / 7")
    add_box(s4, 0.65, 1.50, 13.00, 8.95, fill_color=C_WHITE, border_color=C_LINE)
    add_contained_picture(s4, CAD_VIEWS / "p002_ui_auto_patrol.png", 0.65, 1.50, 13.00, 8.95, pad=0.14)
    for idx, (t, sub, bg) in enumerate([
        ("AUTO_PATROL Active", "0.20 m/s autonomous sweep", C_MINT),
        ("Live Weed Detection", "Bounding box + Target LED ON", C_WHITE),
        ("Clear Path (HC-SR04)", "FL 890 mm / FR 920 mm", C_MINT),
        ("Intervention Log", "Timestamped weed records", C_WHITE),
    ]):
        add_short_tag(s4, 13.95, 1.50 + idx * 2.30, 5.40, 2.05, t, sub, fill_color=bg)
    add_footer(s4, 4, 7, "UI & Software")

    # U5: Web UI Screen 2 — Manual Teleoperation & Obstacle View
    s5 = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s5)
    add_header(s5, "Web UI: Manual Teleoperation & Obstacle View", "UI & SOFTWARE  5 / 7")
    add_box(s5, 0.65, 1.50, 13.00, 8.95, fill_color=C_WHITE, border_color=C_LINE)
    add_contained_picture(s5, CAD_VIEWS / "p002_ui_manual_teleop.png", 0.65, 1.50, 13.00, 8.95, pad=0.14)
    for idx, (t, sub, bg) in enumerate([
        ("MANUAL_TELEOP Mode", "Web D-Pad FWD / LEFT / RIGHT", C_MINT),
        ("Live Motion Telemetry", "v: 0.18 m/s  •  yaw: 18.7°", C_WHITE),
        ("Obstacle Warning", "FL: 185 mm amber bar alert", C_MINT),
        ("500 ms Dead-Man Stop", "Halts on button release", C_WHITE),
    ]):
        add_short_tag(s5, 13.95, 1.50 + idx * 2.30, 5.40, 2.05, t, sub, fill_color=bg)
    add_footer(s5, 5, 7, "UI & Software")

    # U6: Web UI Screen 3 — Emergency Stop & Fault Recovery
    s6 = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s6)
    add_header(s6, "Web UI: Emergency Stop & Fault Recovery", "UI & SOFTWARE  6 / 7")
    add_box(s6, 0.65, 1.50, 13.00, 8.95, fill_color=C_WHITE, border_color=C_LINE)
    add_contained_picture(s6, CAD_VIEWS / "p002_ui_estop_fault.png", 0.65, 1.50, 13.00, 8.95, pad=0.14)
    for idx, (t, sub, bg) in enumerate([
        ("ESTOP_FAULT Latched", "Red status alert + 0.00 m/s", C_MINT),
        ("Instant Cutoff", "Software E-Stop + HW switch", C_WHITE),
        ("Fault Audit Trail", "Logged in bottom status bar", C_MINT),
        ("Safe Reset", "Requires explicit Reset Fault", C_WHITE),
    ]):
        add_short_tag(s6, 13.95, 1.50 + idx * 2.30, 5.40, 2.05, t, sub, fill_color=bg)
    add_footer(s6, 6, 7, "UI & Software")

    # U7: Prototype BOM & Verification
    s7 = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s7)
    add_header(s7, "Prototype BOM & System Verification", "UI & SOFTWARE  7 / 7")
    add_box(s7, 0.65, 1.50, 12.40, 8.95, fill_color=C_WHITE, border_color=C_LINE)
    add_contained_picture(s7, DIAG_DIR / "p002_bom_chart.png", 0.65, 1.50, 12.40, 8.95, pad=0.16)

    add_box(s7, 13.35, 1.50, 6.00, 2.55, fill_color=C_FOREST, border_color=None)
    btb = s7.shapes.add_textbox(Inches(13.60), Inches(1.78), Inches(5.50), Inches(2.00))
    btf = btb.text_frame
    btf.word_wrap = True
    bp0 = btf.paragraphs[0]
    bp0.text = "TOTAL PROTOTYPE COST"
    bp0.alignment = PP_ALIGN.CENTER
    bp0.font.name = "Calibri"
    bp0.font.size = Pt(15)
    bp0.font.bold = True
    bp0.font.color.rgb = C_SAGE
    bp1 = btf.add_paragraph()
    bp1.text = "12,205 EGP"
    bp1.alignment = PP_ALIGN.CENTER
    bp1.font.name = "Calibri"
    bp1.font.size = Pt(52)
    bp1.font.bold = True
    bp1.font.color.rgb = C_WHITE

    for idx, (t, sub, bg) in enumerate([
        ("CAD V1–V4 Passed", "0 mm³ overlap + 60° FOV clear", C_MINT),
        ("Terrain Sim Passed", "94% pitch reduction (50 mm step)", C_WHITE),
        ("Web UI & MQTT", "3 live modes + E-Stop tested", C_MINT),
    ]):
        add_short_tag(s7, 13.35, 4.35 + idx * 2.08, 6.00, 1.88, t, sub, fill_color=bg)
    add_footer(s7, 7, 7, "UI & Software")

    prs.save(str(OUT_UI))
    print(f"Saved {OUT_UI} ({OUT_UI.stat().st_size:,} bytes)")


def main():
    build_mechanical_chunk()
    build_ui_software_chunk()


if __name__ == "__main__":
    main()
