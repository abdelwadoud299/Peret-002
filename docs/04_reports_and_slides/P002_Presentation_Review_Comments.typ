#set page(
  paper: "a4",
  margin: (top: 2cm, bottom: 2cm, left: 2cm, right: 2cm),
  header: context {
    if here().page() > 1 [
      #grid(
        columns: (1fr, auto),
        align(left)[#text(size: 8.5pt, fill: rgb("#194209"), weight: "bold")[PERET-002 (P002) — Presentation Review & Alignment Comments]],
        align(right)[#text(size: 8.5pt, fill: rgb("#6b7280"))[MTI CS492 | Dec 2026]]
      )
      #v(-2pt)
      #line(length: 100%, stroke: 0.5pt + rgb("#9bc487"))
    ]
  },
  footer: context {
    grid(
      columns: (1fr, auto),
      align(left)[#text(size: 8pt, fill: rgb("#6b7280"))[Target Deck: Autonomous_Rover_Presentation_Formatted (1).pptx (46 Slides)]],
      align(right)[#text(size: 8pt, fill: rgb("#6b7280"), weight: "bold")[Page #counter(page).display("1 of 1", both: true)]]
    )
  }
)

#set text(font: "Liberation Sans", size: 9.8pt, fill: rgb("#1e293b"))
#set par(justify: true, leading: 0.6em)

#let forest = rgb("#194209")
#let sage = rgb("#9bc487")
#let mint = rgb("#f0f7ec")

#let box-note(title, body, bg: mint, bd: forest) = rect(
  width: 100%,
  fill: bg,
  stroke: (left: 3pt + bd, rest: 0.5pt + rgb("#cbd5e1")),
  radius: (right: 4pt),
  inset: 9pt,
  [
    #text(weight: "bold", fill: bd, size: 10pt)[#title]
    #v(2pt)
    #body
  ]
)

#align(center)[
  #text(size: 10pt, weight: "bold", fill: sage, tracking: 1.2pt)[MTI CS492 GRADUATION PROJECT — TEAM REVIEW] \
  #v(4pt)
  #text(size: 18pt, weight: "bold", fill: forest)[Presentation Audit & Alignment Comments] \
  #v(2pt)
  #text(size: 10pt, fill: rgb("#475569"))[Detailed review of `Autonomous_Rover_Presentation_Formatted (1).pptx` (46 slides) vs. locked `PERET-002` baseline]
]

#v(8pt)
#box-note("Executive Verdict", [
  The AI & Vision conceptual slides (`S09–S13`) and basic embedded explanations (`S31–S44`) look clean, but the merged deck has *internal hardware contradictions*, *outdated components*, *missing mechanical/safety/IoT sections*, and several *administrative typos* that will draw immediate criticism from examiners if not fixed before submission.
])

== 1. Critical Technical Contradictions (Must Fix)

#table(
  columns: (0.8fr, 2.2fr, 2.4fr),
  inset: 7pt,
  stroke: 0.5pt + rgb("#cbd5e1"),
  fill: (_, row) => if row == 0 { rgb("#e2f0d9") } else { white },
  [*Slide(s)*], [*What the Deck Currently Says*], [*Conflict & Required Fix (`P002` Baseline)*],
  [`S29`, `S45` vs. `S39`],
  [`S29` & `S45` state a *Smartphone* captures images and runs the AI over Wi-Fi/BLE, whereas `S39` states a *Raspberry Pi 4 (2GB)* runs the AI.],
  [*Direct contradiction.* Remove the smartphone/BLE workflow (`S29`, `S45`) and standardize on *Raspberry Pi 4 (ROS 2 Humble + YOLOv8n ONNX) <-> ESP32 (USB-UART CRC-16)* + *Offline Wi-Fi AP & MQTT*.],
  [`S33`],
  [Lists *`L298N`* dual H-bridge motor driver.],
  [Outdated. Replace with *`2× BTS7960` (43A H-Bridge)*—one per differential bank—for higher current headroom and reliability.],
  [`S34`],
  [States *"Quantity: 2 motors (left and right)"*.],
  [Contradicts our *6WD Rocker-Bogie* architecture. Update to *`6× JGA25-370` (100–200 RPM)* encoder gearmotors.],
  [`S36`],
  [Lists *`HC-SR04`* ultrasonic sensor.],
  [Update to *`4× VL53L0X` ToF* (`fl, fr, rl, rr`) isolated through a *`TCA9548A` I2C multiplexer* (with `HC-SR04` noted only as a budget fallback).],
  [`S38`, `S23`],
  [Lists *`650 nm` laser diode* & *"laser interlock check"* in Sequence Diagram.],
  [For safe indoor university demos, replace with *`2× SG90` Pan-Tilt + Target LED/Buzzer* (explicitly framed as a safe indoor proxy for the field laser).],
)

== 2. Administrative, Flow & Polish Issues

- *`S02` (Supervisors):* Lists only _Maryam El-Araby_. Add *Dr. Ahmed Said* (Main Supervisor) and *Jana Walid* (TA) to match `Allocation_of_Final_Project.pdf`.
- *`S03` (Team Members):* Fix spelling typos (_"Tspeeh"_ -> _Tasbeeh_, _"Abdalluh Faraalluh"_ -> _Abdallah Mohamed Faragallah_, _"Raghad"_ -> _Raghad/Raghda_).
- *`S07` vs. `S26` (Literature Review Gap):* `S07` Agenda promises _"8 Papers Review"_, yet `S26` contains only *1 paper* (Shamshiri et al., 2024). Either add a summary table of the other 7 papers or update the agenda count.
- *`S08` (Section Divider):* Contains stray Arabic placeholder text (`"لالاالاتت"`). Remove immediately.
- *`S15` & `S25` (Blank Slides):* Two completely empty slides (`S15`, `S25`) remain in the deck—delete them or populate them.
- *`S09–S13` (AI Conceptual Gap):* Strong phenotyping & domain-shift concepts, but missing concrete model specs. Add a note locking *`YOLOv8n` (`320×320` ONNX INT8, 3 classes: `healthy_leaf`, `diseased_leaf`, `weed`, target `mAP@50 >= 0.75`)*.

== 3. Missing Sections to Merge (`P002_Addition_Slides.pptx`)

+ *4-Layer Software & ROS 2 Architecture* _(Replaces `S28–S29`)_: Explains the deterministic split between React HUD, local Mosquitto MQTT/SQLite, Pi 4 ROS 2 Humble nodes, and ESP32 real-time control.
+ *Updated `P002` Hardware Baseline & Safe Pinout* _(Replaces `S33–S38`)_: Locks `6× JGA25-370`, `2× BTS7960`, `4× VL53L0X` + `TCA9548A`, `MPU6050`, and strapping-safe ESP32 GPIOs.
+ *Power Isolation & Safety Interlocks* _(After `S40`)_: Dual-5V buck isolation (Pi 4 isolated from servos), main fuse before bucks, 12V E-Stop relay (`GPIO39`), `>25°` tilt cutoff, `200 ms` serial & `500 ms` teleop watchdogs.
+ *6WD Rocker-Bogie Mechanical Design (`FreeCAD 26.3`)* _(New section)_: Enclosed `3 mm` MDF/Acrylic sun/dust box, internal wire slots, `-25°` USB Webcam mast, `608ZZ` + `M8` pivots, and `M3`-standardized fasteners.
+ *Uneven-Terrain Kinematics & CAD Verification (`V1`–`V4`)* _(New section)_: Explains why the *Differential Bar* exists ($theta_"body" = 1/2 (theta_L + theta_R)$) with the continuous-wave simulation (`5.78°` rocker -> `0.34°` body pitch) and `V1`–`V4` checks.
+ *Offline MQTT IoT & React Operator Dashboard* _(Replaces `S45`)_: `PERET-002-AP` WPA2 hotspot for dead-signal university halls, MQTT QoS 0/1/2 + LWT + Retained Shadow, SQLite WAL `/api/sync`, and React HUD.
+ *Egypt Priced BOM & Verified Pre-Hardware Progress* _(Before `S46`)_: Cairo retail BOM (`~14.3k–15.2k EGP`, excluding owned ESP32/18650s) + green-check log of passing `pytest`, `g++`, `vite build`, SIL E2E, and `V1`–`V4`.
