# PERET-002 (`P002`) — Fastener & Manufacturing BOM

## 1. Laser-Cut Parts (`3 mm` Standard Cairo Stock)
| File (`mechanical/cad/laser_cut/`) | Qty | Material (Locked) | Purpose |
|---|---:|---|---|
| `box_bottom.dxf` | 1 | `3 mm` MDF / Plywood | Main electronics floor (Pi 4, ESP32, 2× BTS7960, 3S pack, MPU6050) |
| `box_top_lid.dxf` | 1 | `3 mm` Smoked/Clear Acrylic | Sun/dust shield lid (Pi airflow grille, Ø22.5 mm E-Stop, Diff Tower mount) |
| `box_front.dxf` & `box_rear.dxf` | 1 ea | `3 mm` MDF / Plywood | End walls with `24 × 10 mm` wire grommet slots |
| `box_left.dxf` & `box_right.dxf` | 1 ea | `3 mm` MDF / Plywood | Side walls with `Ø5.2 mm` main pivot bores & motor cable slots |

## 2. 3D-Printed Parts (`PETG` preferred or `PLA+`, 40% gyroid infill, 4 walls)
| File | Qty | Notes |
|---|---:|---|
| `rocker_arm.stl` | 2 | Left & Right (with `Ø22 mm` `608ZZ` bore) |
| `bogie_link.stl` | 2 | Left & Right (with `Ø22 mm` `608ZZ` bore) |
| `diff_bar.stl` | 1 | Top pitch-equalizer differential bar |
| `diff_tower.stl` | 1 | Center pivot tower bolted to `box_top_lid` |
| `jga25_mount.stl` | 6 | `JGA25-370` face-mount brackets |
| `webcam_mast.stl` | 1 | Front `-25°` camera mount |

*(Note: `wheel_85mm.stl` is also exported if printing, though off-the-shelf `Ø85 mm` RC rubber wheels are recommended.)*

## 3. Fastener & Bearing Shopping List (`M3`-Standardized for Cairo)
| Item | Qty | Where Used |
|---|---:|---|
| `608ZZ` Ball Bearings (`8×22×7 mm`) | 4 | 2× Main Rocker Pivots + 2× Bogie Pivots |
| `M8 × 45 mm` Hex Bolts + Nyloc Locknuts + Washers *(or `M5` w/ sleeve)* | 4 | Direct `8 mm` fit into `608ZZ` suspension pivots (common at any Cairo *masamir* shop) |
| **`M3 × 16 mm`** Machine Screws + Nuts | 4 | Differential Bar center & Tie-Rod clevises (replaces `M4`) |
| **`M3 × 12 mm`** Machine Screws + Nuts + `M3` Corner L-Brackets | 28 | 5-panel `3 mm` box + `Diff_Center_Tower` + `Webcam_Mast` + Pi 4 clip/cradle |
| **`M3 × 6 mm`** Machine Screws | 12 | `6× JGA25-370` motor face-mount screws |
| **`M3 × 8 mm`** Brass/Nylon Standoffs + Nuts | 12 | `2× BTS7960` + `ESP32` *(for Pi 4, use `M3` screws + zip-ties/printed cradle—do **not** drill the Pi PCB)* |
