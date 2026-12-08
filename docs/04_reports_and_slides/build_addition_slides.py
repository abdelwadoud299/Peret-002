#!/usr/bin/env python3
"""
Builds PERET-002 Team Addition Slides (P002_Addition_Slides.pptx).
Visual-first, minimal-text, unique layout per slide matching the team deck's
20.0" x 11.25" widescreen dimensions and Agri-Green palette.
"""

from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

BASE_DIR = Path(__file__).resolve().parent
CAD_DIR = BASE_DIR / "cad_views"
DIAG_DIR = BASE_DIR / "diagrams"
OUT_PPTX = BASE_DIR / "P002_Addition_Slides.pptx"
TEAM_PPTX = Path("/home/abdelwadoud/Downloads/Autonomous_Rover_Presentation_Formatted (1).pptx")
OUT_MERGED = BASE_DIR / "Autonomous_Rover_Presentation_Merged.pptx"

# Agri-Green Palette
C_FOREST = RGBColor(0x19, 0x42, 0x09)
C_DARK = RGBColor(0x1E, 0x2E, 0x18)
C_SAGE = RGBColor(0x9B, 0xC4, 0x87)
C_MINT = RGBColor(0xD9, 0xEC, 0xCF)
C_BG = RGBColor(0xF6, 0xFA, 0xF4)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_MUTED = RGBColor(0x4B, 0x55, 0x63)
C_PASS_BG = RGBColor(0xDC, 0xFC, 0xE7)
C_PASS_TXT = RGBColor(0x16, 0x65, 0x34)
C_AMBER = RGBColor(0xD9, 0x77, 0x06)


def set_bg(slide, color=C_BG):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_header(slide, title_text, placement_badge):
    # Top accent bar
    bar = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(20.0), Inches(0.14)
    )
    bar.fill.solid()
    bar.fill.fore_color.rgb = C_FOREST
    bar.line.fill.background()

    # Slide Title
    tb = slide.shapes.add_textbox(Inches(0.65), Inches(0.32), Inches(14.5), Inches(0.95))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.text = title_text
    p.font.name = "Calibri"
    p.font.size = Pt(34)
    p.font.bold = True
    p.font.color.rgb = C_FOREST

    # Placement Badge (top right)
    badge = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(15.65), Inches(0.42), Inches(3.7), Inches(0.56)
    )
    badge.adjustments[0] = 0.25
    badge.fill.solid()
    badge.fill.fore_color.rgb = C_MINT
    badge.line.color.rgb = C_SAGE
    badge.line.width = Pt(1.5)
    btf = badge.text_frame
    btf.word_wrap = False
    btf.vertical_anchor = MSO_ANCHOR.MIDDLE
    bp = btf.paragraphs[0]
    bp.text = placement_badge
    bp.alignment = PP_ALIGN.CENTER
    bp.font.name = "Calibri"
    bp.font.size = Pt(15)
    bp.font.bold = True
    bp.font.color.rgb = C_FOREST

    # Subtle divider line
    line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.65), Inches(1.32), Inches(18.7), Inches(0.03)
    )
    line.fill.solid()
    line.fill.fore_color.rgb = C_SAGE
    line.line.fill.background()


def add_footer(slide, slide_num, total=6, merged=False):
    tb = slide.shapes.add_textbox(Inches(0.65), Inches(10.68), Inches(14.0), Inches(0.4))
    tf = tb.text_frame
    tf.margin_left = tf.margin_top = 0
    p = tf.paragraphs[0]
    p.text = (
        "PERET-002  |  Agri-Guard 6WD Autonomous Rover"
        if merged
        else "PERET-002  |  Agri-Guard 6WD Autonomous Rover  —  Team Addition Pack"
    )
    p.font.name = "Calibri"
    p.font.size = Pt(13)
    p.font.color.rgb = C_MUTED

    if not merged:
        nb = slide.shapes.add_textbox(Inches(17.5), Inches(10.68), Inches(1.85), Inches(0.4))
        ntf = nb.text_frame
        ntf.margin_right = ntf.margin_top = 0
        np = ntf.paragraphs[0]
        np.text = f"{slide_num} / {total}"
        np.alignment = PP_ALIGN.RIGHT
        np.font.name = "Calibri"
        np.font.size = Pt(13)
        np.font.bold = True
        np.font.color.rgb = C_FOREST


def add_card(slide, left, top, width, height, fill_color=C_WHITE, border_color=C_SAGE, radius=0.04):
    card = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    card.adjustments[0] = radius
    card.fill.solid()
    card.fill.fore_color.rgb = fill_color
    if border_color is not None:
        card.line.color.rgb = border_color
        card.line.width = Pt(1.5)
    else:
        card.line.fill.background()
    return card


def add_contained_picture(slide, img_path: Path, box_l, box_t, box_w, box_h, pad=0.14):
    """Add image centered inside (box_l, box_t, box_w, box_h) preserving exact aspect ratio."""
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


def add_caption_bar(slide, left, top, width, text, bg_color=C_MINT, txt_color=C_FOREST):
    bar = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(0.46)
    )
    bar.adjustments[0] = 0.2
    bar.fill.solid()
    bar.fill.fore_color.rgb = bg_color
    bar.line.fill.background()
    tf = bar.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.text = text
    p.alignment = PP_ALIGN.CENTER
    p.font.name = "Calibri"
    p.font.size = Pt(15)
    p.font.bold = True
    p.font.color.rgb = txt_color


# ==============================================================================
# SLIDE 1: 4-Layer IoT & ROS 2 Software Architecture
# ==============================================================================
def build_slide_1(prs, layout_idx=6, merged=False):
    slide = prs.slides.add_slide(prs.slide_layouts[layout_idx])
    set_bg(slide)
    add_header(
        slide,
        "4-Layer IoT & ROS 2 Software Architecture",
        "SOFTWARE & IOT" if merged else "INSERT AFTER SLIDE 4",
    )

    # Left: PlantUML 4-Layer Architecture Diagram (67% width)
    add_card(slide, 0.65, 1.55, 12.45, 8.85, fill_color=C_WHITE, border_color=C_SAGE, radius=0.03)
    add_contained_picture(slide, DIAG_DIR / "p002_ros2_arch.png", 0.65, 1.55, 12.45, 8.35, pad=0.18)
    add_caption_bar(slide, 0.85, 9.80, 12.05, "ROS 2 Humble Nodes, Edge Firmware & Offline-First MQTT Stack")

    # Right: 3 concise callout pills
    pills = [
        (
            "L1–L2  |  Edge Control",
            "ESP32 @ 50 Hz",
            "6WD Differential Kinematics\n4x VL53L0X + MPU6050\n2-DOF Pan-Tilt Servo Target",
            C_MINT,
        ),
        (
            "L3  |  ROS 2 Humble",
            "Raspberry Pi 4B (4GB)",
            "YOLOv8n @ 320 px Weed Detection\nNav2 + Visual Servoing Loop\n200 ms Command Watchdog",
            C_WHITE,
        ),
        (
            "L4  |  Offline Cloud & HUD",
            "Mosquitto + FastAPI + React",
            "Local AP Field Hotspot\nSQLite WAL Store-and-Forward\nLive MJPEG + E-Stop Console",
            C_MINT,
        ),
    ]
    for idx, (tag, subtitle, body, bg) in enumerate(pills):
        top = 1.55 + idx * 3.02
        add_card(slide, 13.40, top, 5.95, 2.80, fill_color=bg, border_color=C_SAGE, radius=0.06)

        tb = slide.shapes.add_textbox(Inches(13.65), Inches(top + 0.18), Inches(5.45), Inches(2.45))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = 0

        p0 = tf.paragraphs[0]
        p0.text = tag
        p0.font.name = "Calibri"
        p0.font.size = Pt(22)
        p0.font.bold = True
        p0.font.color.rgb = C_FOREST

        p1 = tf.add_paragraph()
        p1.text = subtitle
        p1.font.name = "Calibri"
        p1.font.size = Pt(16)
        p1.font.bold = True
        p1.font.color.rgb = C_MUTED
        p1.space_after = Pt(8)

        for line_txt in body.split("\n"):
            pl = tf.add_paragraph()
            pl.text = f"•  {line_txt}"
            pl.font.name = "Calibri"
            pl.font.size = Pt(16)
            pl.font.color.rgb = C_DARK
            pl.space_after = Pt(3)

    add_footer(slide, 1, merged=merged)


# ==============================================================================
# SLIDE 2: Power Distribution & Safety FSM
# ==============================================================================
def build_slide_2(prs, layout_idx=6, merged=False):
    slide = prs.slides.add_slide(prs.slide_layouts[layout_idx])
    set_bg(slide)
    add_header(
        slide,
        "Power Distribution & Safety State Machine",
        "POWER & SAFETY" if merged else "INSERT AFTER SLIDE 6",
    )

    # Left: PlantUML FSM State Diagram
    add_card(slide, 0.65, 1.55, 10.65, 8.85, fill_color=C_WHITE, border_color=C_SAGE, radius=0.03)
    add_contained_picture(slide, DIAG_DIR / "p002_fsm_state.png", 0.65, 1.55, 10.65, 8.35, pad=0.18)
    add_caption_bar(slide, 0.85, 9.80, 10.25, "Deterministic Fail-Safe FSM — Zero Uncontrolled Motion")

    # Right Top: Dual-5V Isolated Power Tree
    add_card(slide, 11.60, 1.55, 7.75, 4.35, fill_color=C_WHITE, border_color=C_SAGE, radius=0.04)
    pt_title = slide.shapes.add_textbox(Inches(11.85), Inches(1.70), Inches(7.25), Inches(0.5))
    pt_tf = pt_title.text_frame
    pt_p = pt_tf.paragraphs[0]
    pt_p.text = "Isolated Dual-5V Power Tree"
    pt_p.font.name = "Calibri"
    pt_p.font.size = Pt(21)
    pt_p.font.bold = True
    pt_p.font.color.rgb = C_FOREST

    # Source Box
    src = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(11.90), Inches(2.35), Inches(2.15), Inches(3.20)
    )
    src.adjustments[0] = 0.08
    src.fill.solid()
    src.fill.fore_color.rgb = C_FOREST
    src.line.fill.background()
    stf = src.text_frame
    stf.word_wrap = True
    stf.vertical_anchor = MSO_ANCHOR.MIDDLE
    sp = stf.paragraphs[0]
    sp.text = "3S 11.1V\nLiPo Pack\n\n+ Main Fuse\n& E-Stop"
    sp.alignment = PP_ALIGN.CENTER
    sp.font.name = "Calibri"
    sp.font.size = Pt(18)
    sp.font.bold = True
    sp.font.color.rgb = C_WHITE

    # 3 Rails on Right
    rails = [
        ("11.1V Direct", "2x BTS7960 -> 6WD Motors", C_MINT),
        ("5V / 3A UBEC #1", "ESP32 + 2-DOF Servos", C_BG),
        ("5V / 3A UBEC #2", "Raspberry Pi 4B (Isolated)", C_MINT),
    ]
    for idx, (r_title, r_sub, r_bg) in enumerate(rails):
        ry = 2.35 + idx * 1.12
        # Arrow connector
        arr = slide.shapes.add_shape(
            MSO_SHAPE.RIGHT_ARROW, Inches(14.15), Inches(ry + 0.30), Inches(0.42), Inches(0.34)
        )
        arr.fill.solid()
        arr.fill.fore_color.rgb = C_SAGE
        arr.line.fill.background()

        rb = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE, Inches(14.65), Inches(ry), Inches(4.40), Inches(0.95)
        )
        rb.adjustments[0] = 0.12
        rb.fill.solid()
        rb.fill.fore_color.rgb = r_bg
        rb.line.color.rgb = C_SAGE
        rb.line.width = Pt(1.2)
        rtf = rb.text_frame
        rtf.word_wrap = True
        rtf.vertical_anchor = MSO_ANCHOR.MIDDLE
        rp0 = rtf.paragraphs[0]
        rp0.text = r_title
        rp0.font.name = "Calibri"
        rp0.font.size = Pt(16)
        rp0.font.bold = True
        rp0.font.color.rgb = C_FOREST
        rp1 = rtf.add_paragraph()
        rp1.text = r_sub
        rp1.font.name = "Calibri"
        rp1.font.size = Pt(14)
        rp1.font.color.rgb = C_DARK

    # Right Bottom: 2x2 Safety Metric Tiles
    metrics = [
        ("200 ms", "CMD_VEL Watchdog\nAuto-Stop Timeout"),
        ("500 ms", "MQTT LWT Disconnect\nSafe Halt Trigger"),
        ("> 25°", "MPU6050 Tilt Cutoff\nRoll / Pitch Guard"),
        ("< 200 mm", "4x VL53L0X ToF\nCollision Freeze"),
    ]
    for idx, (big_val, desc) in enumerate(metrics):
        col = idx % 2
        row = idx // 2
        mx = 11.60 + col * 3.96
        my = 6.15 + row * 2.18
        add_card(slide, mx, my, 3.78, 2.02, fill_color=C_WHITE, border_color=C_SAGE, radius=0.06)

        tb = slide.shapes.add_textbox(Inches(mx + 0.18), Inches(my + 0.22), Inches(3.42), Inches(1.6))
        tf = tb.text_frame
        tf.word_wrap = True
        p0 = tf.paragraphs[0]
        p0.text = big_val
        p0.alignment = PP_ALIGN.CENTER
        p0.font.name = "Calibri"
        p0.font.size = Pt(34)
        p0.font.bold = True
        p0.font.color.rgb = C_FOREST

        p1 = tf.add_paragraph()
        p1.text = desc
        p1.alignment = PP_ALIGN.CENTER
        p1.font.name = "Calibri"
        p1.font.size = Pt(15)
        p1.font.color.rgb = C_MUTED

    add_footer(slide, 2, merged=merged)


# ==============================================================================
# SLIDE 3: 6WD Rocker-Bogie Mechanical Architecture
# ==============================================================================
def build_slide_3(prs, layout_idx=6, merged=False):
    slide = prs.slides.add_slide(prs.slide_layouts[layout_idx])
    set_bg(slide)
    add_header(
        slide,
        "6WD Rocker-Bogie Mechanical Architecture",
        "MECHANICAL CAD" if merged else "INSERT AFTER SLIDE 8",
    )

    # Left CAD Card: DWG-01 4-View Orthographic & Isometric
    add_card(slide, 0.65, 1.55, 9.20, 7.05, fill_color=C_WHITE, border_color=C_SAGE, radius=0.03)
    add_contained_picture(slide, CAD_DIR / "p002_dwg01_blueprint.png", 0.65, 1.55, 9.20, 6.50, pad=0.14)
    add_caption_bar(slide, 0.85, 8.05, 8.80, "DWG-01  —  Orthographic & Isometric Engineering Blueprint")

    # Right CAD Card: Shaded 3D Labeled Assembly
    add_card(slide, 10.15, 1.55, 9.20, 7.05, fill_color=C_WHITE, border_color=C_SAGE, radius=0.03)
    add_contained_picture(slide, CAD_DIR / "p002_labeled_architecture.png", 10.15, 1.55, 9.20, 6.50, pad=0.14)
    add_caption_bar(slide, 10.35, 8.05, 8.80, "3D Shaded Assembly  —  Labeled Subsystems & Payload")

    # Bottom Row: 3 Spec Chips
    chips = [
        ("3 mm Laser-Cut MDF / Acrylic", "Rapid flat-pack fabrication for chassis & linkage arms"),
        ("608ZZ Bearings + M8 / M3", "Zero-bind differential & bogie pivot joints"),
        ("105 mm Belly Clearance", "372 mm outer track x 385 mm overall length"),
    ]
    for idx, (c_title, c_sub) in enumerate(chips):
        cx = 0.65 + idx * 6.32
        add_card(slide, cx, 8.85, 6.06, 1.55, fill_color=C_MINT, border_color=C_SAGE, radius=0.08)
        tb = slide.shapes.add_textbox(Inches(cx + 0.22), Inches(8.98), Inches(5.62), Inches(1.28))
        tf = tb.text_frame
        tf.word_wrap = True
        p0 = tf.paragraphs[0]
        p0.text = c_title
        p0.alignment = PP_ALIGN.CENTER
        p0.font.name = "Calibri"
        p0.font.size = Pt(21)
        p0.font.bold = True
        p0.font.color.rgb = C_FOREST

        p1 = tf.add_paragraph()
        p1.text = c_sub
        p1.alignment = PP_ALIGN.CENTER
        p1.font.name = "Calibri"
        p1.font.size = Pt(15)
        p1.font.color.rgb = C_DARK

    add_footer(slide, 3, merged=merged)


# ==============================================================================
# SLIDE 4: Kinematic Terrain Verification (FreeCAD + Sim)
# ==============================================================================
def build_slide_4(prs, layout_idx=6, merged=False):
    slide = prs.slides.add_slide(prs.slide_layouts[layout_idx])
    set_bg(slide)
    add_header(
        slide,
        "Kinematic Terrain Verification (FreeCAD + Sim)",
        "KINEMATICS & SIM" if merged else "INSERT AFTER SLIDE 9",
    )

    # Left: Animated Terrain Traversal GIF
    add_card(slide, 0.65, 1.55, 11.20, 8.85, fill_color=C_WHITE, border_color=C_SAGE, radius=0.03)
    add_contained_picture(slide, CAD_DIR / "p002_terrain_sim.gif", 0.65, 1.55, 11.20, 8.35, pad=0.16)
    add_caption_bar(slide, 0.85, 9.80, 10.80, "6WD Differential Rocker-Bogie Traversing 50 mm Ridge Obstacle")

    # Right Top: Hero KPI Card
    add_card(slide, 12.15, 1.55, 7.20, 4.15, fill_color=C_FOREST, border_color=None, radius=0.05)
    tb = slide.shapes.add_textbox(Inches(12.45), Inches(1.85), Inches(6.60), Inches(3.60))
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
    p1.font.size = Pt(76)
    p1.font.bold = True
    p1.font.color.rgb = C_WHITE

    p2 = tf.add_paragraph()
    p2.text = "5.78°  ->  0.34°"
    p2.alignment = PP_ALIGN.CENTER
    p2.font.name = "Calibri"
    p2.font.size = Pt(30)
    p2.font.bold = True
    p2.font.color.rgb = C_MINT

    p3 = tf.add_paragraph()
    p3.text = "Over 50 mm step height (stabilizes Edge AI camera)"
    p3.alignment = PP_ALIGN.CENTER
    p3.font.name = "Calibri"
    p3.font.size = Pt(15)
    p3.font.color.rgb = C_SAGE

    # Right Bottom: 2x2 FreeCAD V1-V4 Clearance Badges
    checks = [
        ("V1", "Linkage Envelope", "Zero chassis-arm collision"),
        ("V2", "Wheel Travel", "±65 mm vertical articulation"),
        ("V3", "Belly Clearance", "105 mm static ground gap"),
        ("V4", "Diff Pivot Sweep", "Full-stroke free rotation"),
    ]
    for idx, (code, title, detail) in enumerate(checks):
        col = idx % 2
        row = idx // 2
        cx = 12.15 + col * 3.68
        cy = 5.95 + row * 2.28
        add_card(slide, cx, cy, 3.52, 2.12, fill_color=C_WHITE, border_color=C_SAGE, radius=0.06)

        # PASS pill
        pill = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE, Inches(cx + 0.20), Inches(cy + 0.20), Inches(1.45), Inches(0.44)
        )
        pill.adjustments[0] = 0.35
        pill.fill.solid()
        pill.fill.fore_color.rgb = C_PASS_BG
        pill.line.fill.background()
        ptf = pill.text_frame
        ptf.vertical_anchor = MSO_ANCHOR.MIDDLE
        pp = ptf.paragraphs[0]
        pp.text = f"{code}  PASS"
        pp.alignment = PP_ALIGN.CENTER
        pp.font.name = "Calibri"
        pp.font.size = Pt(14)
        pp.font.bold = True
        pp.font.color.rgb = C_PASS_TXT

        ctb = slide.shapes.add_textbox(Inches(cx + 0.20), Inches(cy + 0.78), Inches(3.12), Inches(1.18))
        ctf = ctb.text_frame
        ctf.word_wrap = True
        cp0 = ctf.paragraphs[0]
        cp0.text = title
        cp0.font.name = "Calibri"
        cp0.font.size = Pt(19)
        cp0.font.bold = True
        cp0.font.color.rgb = C_FOREST

        cp1 = ctf.add_paragraph()
        cp1.text = detail
        cp1.font.name = "Calibri"
        cp1.font.size = Pt(14)
        cp1.font.color.rgb = C_MUTED

    add_footer(slide, 4, merged=merged)


# ==============================================================================
# SLIDE 5: Offline-First Field Telemetry & Operator HUD
# ==============================================================================
def build_slide_5(prs, layout_idx=6, merged=False):
    slide = prs.slides.add_slide(prs.slide_layouts[layout_idx])
    set_bg(slide)
    add_header(
        slide,
        "Offline-First Field Telemetry & Operator HUD",
        "TELEMETRY & HUD" if merged else "INSERT AFTER SLIDE 10",
    )

    # Left: Live React Operator HUD Screenshot (65% width)
    add_card(slide, 0.65, 1.55, 12.20, 8.85, fill_color=C_WHITE, border_color=C_SAGE, radius=0.03)
    add_contained_picture(slide, CAD_DIR / "p002_react_hud_live.png", 0.65, 1.55, 12.20, 8.35, pad=0.14)
    add_caption_bar(
        slide,
        0.85,
        9.80,
        11.80,
        "Live React Operator HUD  —  MJPEG Edge AI Feed, Teleop, ToF Bars & Sync Log",
    )

    # Right: 3 IoT Resilience Badges
    badges = [
        (
            "PERET-002-AP",
            "Local Field Wi-Fi Hotspot",
            "Operates completely offline in rural greenhouses with zero internet dependency.",
            C_MINT,
        ),
        (
            "MQTT QoS 0/1/2 + LWT",
            "Deterministic Broker Link",
            "QoS 0 telemetry, QoS 1 intervention logs, QoS 2 E-Stop & Last Will disconnect guard.",
            C_WHITE,
        ),
        (
            "SQLite WAL Sync",
            "Store-and-Forward Buffer",
            "Logs every weed detection locally; auto-syncs to central dashboard when uplink returns.",
            C_MINT,
        ),
    ]
    for idx, (title, sub, desc, bg) in enumerate(badges):
        by = 1.55 + idx * 3.02
        add_card(slide, 13.15, by, 6.20, 2.80, fill_color=bg, border_color=C_SAGE, radius=0.06)

        tb = slide.shapes.add_textbox(Inches(13.42), Inches(by + 0.22), Inches(5.66), Inches(2.38))
        tf = tb.text_frame
        tf.word_wrap = True
        p0 = tf.paragraphs[0]
        p0.text = title
        p0.font.name = "Calibri"
        p0.font.size = Pt(24)
        p0.font.bold = True
        p0.font.color.rgb = C_FOREST

        p1 = tf.add_paragraph()
        p1.text = sub
        p1.font.name = "Calibri"
        p1.font.size = Pt(16)
        p1.font.bold = True
        p1.font.color.rgb = C_MUTED
        p1.space_after = Pt(8)

        p2 = tf.add_paragraph()
        p2.text = desc
        p2.font.name = "Calibri"
        p2.font.size = Pt(16)
        p2.font.color.rgb = C_DARK

    add_footer(slide, 5, merged=merged)


# ==============================================================================
# SLIDE 6: Cairo Prototype BOM & Verification Status
# ==============================================================================
def build_slide_6(prs, layout_idx=6, merged=False):
    slide = prs.slides.add_slide(prs.slide_layouts[layout_idx])
    set_bg(slide)
    add_header(
        slide,
        "Cairo Prototype BOM & Verification Status",
        "BOM & VERIFICATION" if merged else "INSERT AFTER SLIDE 13",
    )

    # Left: Horizontal BOM Cost Chart
    add_card(slide, 0.65, 1.55, 11.00, 8.85, fill_color=C_WHITE, border_color=C_SAGE, radius=0.03)
    add_contained_picture(slide, DIAG_DIR / "p002_bom_chart.png", 0.65, 1.55, 11.00, 8.35, pad=0.18)
    add_caption_bar(slide, 0.85, 9.80, 10.60, "Total Prototype BOM: 15,865 EGP  —  100% Cairo Retail Estimate")

    # Right: 2x3 Verification Check Grid
    checks = [
        ("pytest", "Backend & SQLite\nStore-and-Forward"),
        ("g++ Build", "ESP32 Firmware\n& Safety FSM"),
        ("vite build", "React Operator HUD\nProduction Bundle"),
        ("SIL E2E", "Mosquitto + FastAPI\n+ Mock Rover"),
        ("FreeCAD V1–V4", "Geometric Clearance\nAll 4 Checks Pass"),
        ("Terrain Sim", "50 mm Step Test\n94% Pitch Reduction"),
    ]
    for idx, (name, detail) in enumerate(checks):
        col = idx % 2
        row = idx // 2
        cx = 11.95 + col * 3.78
        cy = 1.55 + row * 3.00
        add_card(slide, cx, cy, 3.62, 2.80, fill_color=C_WHITE, border_color=C_SAGE, radius=0.06)

        pill = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE, Inches(cx + 0.22), Inches(cy + 0.24), Inches(1.40), Inches(0.42)
        )
        pill.adjustments[0] = 0.35
        pill.fill.solid()
        pill.fill.fore_color.rgb = C_PASS_BG
        pill.line.fill.background()
        ptf = pill.text_frame
        ptf.vertical_anchor = MSO_ANCHOR.MIDDLE
        pp = ptf.paragraphs[0]
        pp.text = "VERIFIED"
        pp.alignment = PP_ALIGN.CENTER
        pp.font.name = "Calibri"
        pp.font.size = Pt(13)
        pp.font.bold = True
        pp.font.color.rgb = C_PASS_TXT

        tb = slide.shapes.add_textbox(Inches(cx + 0.22), Inches(cy + 0.82), Inches(3.18), Inches(1.78))
        tf = tb.text_frame
        tf.word_wrap = True
        p0 = tf.paragraphs[0]
        p0.text = name
        p0.font.name = "Calibri"
        p0.font.size = Pt(22)
        p0.font.bold = True
        p0.font.color.rgb = C_FOREST
        p0.space_after = Pt(6)

        p1 = tf.add_paragraph()
        p1.text = detail
        p1.font.name = "Calibri"
        p1.font.size = Pt(15)
        p1.font.color.rgb = C_MUTED

    add_footer(slide, 6, merged=merged)


def build_standalone():
    prs = Presentation()
    prs.slide_width = Inches(20.0)
    prs.slide_height = Inches(11.25)

    build_slide_1(prs, layout_idx=6, merged=False)
    build_slide_2(prs, layout_idx=6, merged=False)
    build_slide_3(prs, layout_idx=6, merged=False)
    build_slide_4(prs, layout_idx=6, merged=False)
    build_slide_5(prs, layout_idx=6, merged=False)
    build_slide_6(prs, layout_idx=6, merged=False)

    prs.save(str(OUT_PPTX))
    print(f"Saved {OUT_PPTX} ({OUT_PPTX.stat().st_size:,} bytes)")


def build_merged():
    if not TEAM_PPTX.exists():
        print(f"Skipping merge: {TEAM_PPTX} not found")
        return

    prs = Presentation(str(TEAM_PPTX))
    orig_count = len(prs.slides)  # 46

    # Build the 6 new slides on DEFAULT (layout 11, 0 placeholders)
    build_slide_1(prs, layout_idx=11, merged=True)  # index orig_count + 0
    build_slide_2(prs, layout_idx=11, merged=True)  # index orig_count + 1
    build_slide_3(prs, layout_idx=11, merged=True)  # index orig_count + 2
    build_slide_4(prs, layout_idx=11, merged=True)  # index orig_count + 3
    build_slide_5(prs, layout_idx=11, merged=True)  # index orig_count + 4
    build_slide_6(prs, layout_idx=11, merged=True)  # index orig_count + 5

    # Reorder sldIdLst to place each new slide at its logical section:
    # - Slide 1 (4-Layer IoT & ROS 2) after team Slide 28 (idx 27)
    # - Slides 3 & 4 (6WD Rocker-Bogie + Kinematics) after team Slide 34 (idx 33)
    # - Slide 2 (Power Distribution & Safety FSM) after team Slide 40 (idx 39)
    # - Slides 5 & 6 (Telemetry HUD + BOM/Verification) after team Slide 45 (idx 44), before Thank You (idx 45)
    sldIdLst = prs.slides._sldIdLst
    all_ids = list(sldIdLst)
    orig_ids = all_ids[:orig_count]
    new_ids = all_ids[orig_count:]  # [s1, s2, s3, s4, s5, s6]

    ordered = (
        orig_ids[:28]
        + [new_ids[0]]
        + orig_ids[28:34]
        + [new_ids[2], new_ids[3]]
        + orig_ids[34:40]
        + [new_ids[1]]
        + orig_ids[40:45]
        + [new_ids[4], new_ids[5]]
        + orig_ids[45:]
    )

    for el in list(sldIdLst):
        sldIdLst.remove(el)
    for el in ordered:
        sldIdLst.append(el)

    prs.save(str(OUT_MERGED))
    print(f"Saved {OUT_MERGED} ({len(prs.slides)} slides, {OUT_MERGED.stat().st_size:,} bytes)")


def main():
    build_standalone()
    build_merged()


if __name__ == "__main__":
    main()
