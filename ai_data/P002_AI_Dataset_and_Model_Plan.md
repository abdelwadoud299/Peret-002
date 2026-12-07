# PERET-002 (`P002`) — AI Dataset, Phenotyping & Edge Model Plan

**Source Alignment:** Merged from `Autonomous_Rover_Presentation_v4_2.pptx` (Slides 18, 62–65) & `Autonomous_Rover_Presentation_Formatted.pptx` (Slide 14)  
**Target Runtime:** Raspberry Pi 4 (2GB, Ubuntu 22.04 Headless + `zram`) — `ONNX Runtime INT8`

---

## 1. Detection Scope & Phenotyping Cues

The single-camera perception pipeline (`vision_yolo_node`) handles two core visual tasks:
1. **Plant Disease Detection (Foliar Pathology — e.g., Potato/Tomato):**
   - **Chlorosis:** Yellowing caused by reduced chlorophyll content.
   - **Necrosis:** Dark/brown dead plant tissue.
   - **Lesion Morphology:** Shape, size, and spatial distribution of damaged leaf regions.
2. **Harmful Weed Recognition & Localization:**
   - Distinguishing weeds from cultivated crop leaves and outputting bounding-box center offsets `(dx, dy)` for pan-tilt targeting.

### Focused Class List (2–4 Classes)
- `healthy_leaf`
- `diseased_leaf` (early/late blight symptoms)
- `weed`

---

## 2. Domain Shift & Data Augmentation Strategy

To prevent accuracy drops when moving from public datasets to real university hall / field lighting (**Domain Shift**):
- **Key Challenges Addressed:**
  - Illumination and shadow variations (indoor hall LEDs vs. window glare).
  - Complex soil, pot, and floor backgrounds.
  - Leaf overlap and partial symptom occlusion.
- **Mitigation Plan:**
  - Combine open-source leaf/weed datasets (e.g., PlantVillage / public weed sets) with **custom calibration photos** of the actual **potted plants and plastic/printed weed props** under university hall lighting.
  - Apply training augmentations: random brightness/contrast/HSV jitter, horizontal/vertical flips, scale/crop, and mosaic augmentation.

---

## 3. Model Pipeline & Acceptance Targets

```text
USB Webcam Frame ──► Resize (320×320) & Normalize ──► YOLOv8n (ONNX INT8) ──► NMS (conf ≥ 0.55) ──► (class, conf, dx, dy) + Annotated JPEG
```

- **Architecture:** `YOLOv8n` (CNN backbone feature extraction → hierarchical feature maps → single-stage object detection).
- **Quantization:** Exported to **ONNX INT8** (`320×320` input) for CPU execution on Raspberry Pi 4 (2GB).
- **Acceptance Targets:**
  - Validation / prop test accuracy: **`mAP@50 ≥ 0.75`**
  - Edge inference throughput: **`≥ 5 FPS`** on Pi 4 (2GB) CPU
  - Confidence threshold: **`≥ 0.55`** before triggering `TARGET_INTERVENE`
