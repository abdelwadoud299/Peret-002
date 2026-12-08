"""Generate a DWG-01 4-view orthographic + isometric engineering blueprint from p002_chassis.FCStd."""

import os
import re
import subprocess
import FreeCAD as App
import Part
import TechDraw

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(BASE_DIR)
FCSTD_PATH = os.path.join(BASE_DIR, "cad", "p002_chassis.FCStd")
OUT_SVG = "/tmp/p002_dwg01.svg"
OUT_PNG = os.path.join(ROOT_DIR, "docs", "04_reports_and_slides", "cad_views", "p002_dwg01_blueprint.png")

doc = App.openDocument(FCSTD_PATH)
# Project external structural & payload geometry (exclude internal high-poly Pi/ESP32 hidden inside box)
shapes = [
    o.Shape for o in doc.Objects
    if hasattr(o, "Shape") and not o.Name.startswith(("Raspberry_Pi", "ESP32", "Battery", "BTS7960"))
]
comp = Part.makeCompound(shapes)


def extract_paths(svg_frag: str) -> str:
    # FreeCAD Drawing.projectToSVG returns <g ...>...</g> with strokes
    return svg_frag


# 4 projections: Side (XZ), Front (YZ), Top (XY), Isometric
svg_side = TechDraw.projectToSVG(comp, App.Vector(0, 1, 0), "ShowHiddenLines=false")
svg_front = TechDraw.projectToSVG(comp, App.Vector(1, 0, 0), "ShowHiddenLines=false")
svg_top = TechDraw.projectToSVG(comp, App.Vector(0, 0, 1), "ShowHiddenLines=false")
svg_iso = TechDraw.projectToSVG(comp, App.Vector(1, -1, 0.8), "ShowHiddenLines=false")

# Clean stroke widths for uniform crisp CAD look
def clean_svg(frag: str) -> str:
    frag = re.sub(r'stroke-width="[^"]*"', 'stroke-width="0.9"', frag)
    frag = re.sub(r'stroke="[^"]*"', 'stroke="#111827"', frag)
    return frag

W, H = 1600, 1131
sheet = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <rect width="{W}" height="{H}" fill="#FFFFFF"/>
  <!-- Outer & Inner Engineering Border -->
  <rect x="24" y="24" width="{W-48}" height="{H-48}" fill="none" stroke="#111827" stroke-width="2.5"/>
  <rect x="32" y="32" width="{W-64}" height="{H-64}" fill="none" stroke="#111827" stroke-width="1"/>

  <defs>
    <marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#111827"/>
    </marker>
  </defs>

  <!-- 1. SIDE VIEW (ELEVATION) -->
  <g transform="translate(360, 415) scale(1.05) rotate(-90)">
    {clean_svg(svg_side)}
  </g>
  <!-- Side Dimensions -->
  <line x1="115" y1="415" x2="115" y2="178" stroke="#111827" stroke-width="1.2" marker-start="url(#arr)" marker-end="url(#arr)"/>
  <text x="105" y="295" font-family="Liberation Sans, Arial" font-size="15" font-weight="bold" text-anchor="end" fill="#111827">223.0</text>
  <line x1="165" y1="415" x2="165" y2="305" stroke="#111827" stroke-width="1.2" marker-start="url(#arr)" marker-end="url(#arr)"/>
  <text x="158" y="362" font-family="Liberation Sans, Arial" font-size="14" text-anchor="end" fill="#111827">105.0</text>
  <line x1="188" y1="455" x2="532" y2="455" stroke="#111827" stroke-width="1.2" marker-start="url(#arr)" marker-end="url(#arr)"/>
  <text x="360" y="447" font-family="Liberation Sans, Arial" font-size="15" font-weight="bold" text-anchor="middle" fill="#111827">300.0 (WHEELBASE)</text>
  <text x="360" y="492" font-family="Liberation Sans, Arial" font-size="17" font-weight="bold" text-anchor="middle" fill="#111827">SIDE VIEW (ELEVATION)</text>

  <!-- 2. FRONT VIEW -->
  <g transform="translate(930, 415) scale(1.05) rotate(-90)">
    {clean_svg(svg_front)}
  </g>
  <line x1="734" y1="455" x2="1126" y2="455" stroke="#111827" stroke-width="1.2" marker-start="url(#arr)" marker-end="url(#arr)"/>
  <text x="930" y="447" font-family="Liberation Sans, Arial" font-size="15" font-weight="bold" text-anchor="middle" fill="#111827">372.0 (OUTER TRACK)</text>
  <text x="930" y="492" font-family="Liberation Sans, Arial" font-size="17" font-weight="bold" text-anchor="middle" fill="#111827">FRONT VIEW</text>

  <!-- 3. TOP PLAN VIEW -->
  <g transform="translate(360, 790) scale(1.10)">
    {clean_svg(svg_top)}
  </g>
  <line x1="138" y1="1040" x2="582" y2="1040" stroke="#111827" stroke-width="1.2" marker-start="url(#arr)" marker-end="url(#arr)"/>
  <text x="360" y="1032" font-family="Liberation Sans, Arial" font-size="15" font-weight="bold" text-anchor="middle" fill="#111827">385.0 (OVERALL LENGTH INCL. GIMBAL)</text>
  <text x="360" y="1072" font-family="Liberation Sans, Arial" font-size="17" font-weight="bold" text-anchor="middle" fill="#111827">TOP PLAN VIEW</text>

  <!-- 4. ISOMETRIC VIEW -->
  <g transform="translate(1020, 765) scale(1.12) rotate(180)">
    {clean_svg(svg_iso)}
  </g>
  <text x="990" y="965" font-family="Liberation Sans, Arial" font-size="17" font-weight="bold" text-anchor="middle" fill="#111827">ISOMETRIC VIEW (NTS)</text>

  <!-- GENERAL SPECIFICATIONS TABLE (Top Right) -->
  <g transform="translate(1220, 52)">
    <rect x="0" y="0" width="330" height="36" fill="#E5E7EB" stroke="#111827" stroke-width="1.5"/>
    <text x="165" y="24" font-family="Liberation Sans, Arial" font-size="15" font-weight="bold" text-anchor="middle" fill="#111827">GENERAL SPECIFICATIONS</text>
    <rect x="0" y="36" width="330" height="270" fill="#FFFFFF" stroke="#111827" stroke-width="1.5"/>
    <text x="12" y="62" font-family="Liberation Sans, Arial" font-size="13.5" fill="#111827">CHASSIS: 3 mm MDF/ACRYLIC ENCLOSURE</text>
    <line x1="0" y1="74" x2="330" y2="74" stroke="#CBD5E1" stroke-width="1"/>
    <text x="12" y="96" font-family="Liberation Sans, Arial" font-size="13.5" fill="#111827">DRIVE: 6WD JGA25-370 (100-200 RPM)</text>
    <line x1="0" y1="108" x2="330" y2="108" stroke="#CBD5E1" stroke-width="1"/>
    <text x="12" y="130" font-family="Liberation Sans, Arial" font-size="13.5" fill="#111827">SUSPENSION: ROCKER-BOGIE + DIFF BAR</text>
    <line x1="0" y1="142" x2="330" y2="142" stroke="#CBD5E1" stroke-width="1"/>
    <text x="12" y="164" font-family="Liberation Sans, Arial" font-size="13.5" fill="#111827">WHEELS: DIA 85 x 32 MM (608ZZ + M8)</text>
    <line x1="0" y1="176" x2="330" y2="176" stroke="#CBD5E1" stroke-width="1"/>
    <text x="12" y="198" font-family="Liberation Sans, Arial" font-size="13.5" fill="#111827">BELLY CLEARANCE: 105.0 MM</text>
    <line x1="0" y1="210" x2="330" y2="210" stroke="#CBD5E1" stroke-width="1"/>
    <text x="12" y="232" font-family="Liberation Sans, Arial" font-size="13.5" fill="#111827">POWER: 12V 3S 18650 + 5V/3A BUCK</text>
    <line x1="0" y1="244" x2="330" y2="244" stroke="#CBD5E1" stroke-width="1"/>
    <text x="12" y="266" font-family="Liberation Sans, Arial" font-size="13.5" fill="#111827">SENSORS: 4x HC-SR04, MPU6050, PHONE CAM</text>
    <line x1="0" y1="278" x2="330" y2="278" stroke="#CBD5E1" stroke-width="1"/>
    <text x="12" y="298" font-family="Liberation Sans, Arial" font-size="13.5" fill="#111827">PAYLOAD: 2x SG90 PAN-TILT + E-STOP</text>
  </g>

  <!-- TITLE BLOCK (Bottom Right) -->
  <g transform="translate(960, 995)">
    <rect x="0" y="0" width="590" height="94" fill="#FFFFFF" stroke="#111827" stroke-width="1.5"/>
    <line x1="0" y1="44" x2="590" y2="44" stroke="#111827" stroke-width="1"/>
    <line x1="420" y1="44" x2="420" y2="94" stroke="#111827" stroke-width="1"/>
    <line x1="505" y1="44" x2="505" y2="94" stroke="#111827" stroke-width="1"/>
    <text x="14" y="20" font-family="Liberation Sans, Arial" font-size="12" fill="#4B5563">PROJECT</text>
    <text x="14" y="38" font-family="Liberation Sans, Arial" font-size="16" font-weight="bold" fill="#111827">PERET-002 (P002) — 6WD AUTONOMOUS ROVER</text>
    <text x="14" y="62" font-family="Liberation Sans, Arial" font-size="12" fill="#4B5563">DRAWING TITLE</text>
    <text x="14" y="82" font-family="Liberation Sans, Arial" font-size="14" font-weight="bold" fill="#111827">GENERAL ASSEMBLY — ORTHOGRAPHIC &amp; ISOMETRIC</text>
    <text x="432" y="62" font-family="Liberation Sans, Arial" font-size="12" fill="#4B5563">UNITS</text>
    <text x="432" y="82" font-family="Liberation Sans, Arial" font-size="14" font-weight="bold" fill="#111827">MM</text>
    <text x="518" y="62" font-family="Liberation Sans, Arial" font-size="12" fill="#4B5563">DWG NO.</text>
    <text x="518" y="82" font-family="Liberation Sans, Arial" font-size="14" font-weight="bold" fill="#111827">DWG-01</text>
  </g>
</svg>
"""

with open(OUT_SVG, "w") as f:
    f.write(sheet)

subprocess.run(["rsvg-convert", "-w", "2200", OUT_SVG, "-o", OUT_PNG], check=True)
print(f"Saved {OUT_PNG} ({os.path.getsize(OUT_PNG)} B)")
