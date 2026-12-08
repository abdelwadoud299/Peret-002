#!/usr/bin/env bash
set -euo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "Fetching login-free STEP component models from FreeCAD-library..."
curl -sL -o "$DIR/Servo-sg90.step" \
  "https://raw.githubusercontent.com/FreeCAD/FreeCAD-library/master/Electrical%20Parts/Servos/SG-90/Servo-sg90.step"
curl -sL -o "$DIR/ESP32_DevKit_V1.step" \
  "https://raw.githubusercontent.com/FreeCAD/FreeCAD-library/master/Computing/SingleBoardComputers/ESP32/ESP32_DOIT_DevKit_v1/ESP32_DOIT_DevKit_V1.step"
curl -sL -o "$DIR/Raspberry_Pi_4B.step" \
  "https://raw.githubusercontent.com/FreeCAD/FreeCAD-library/master/Computing/SingleBoardComputers/Raspberry/Raspberry%20Pi%204B/Raspberry%20Pi%204B.step"

ls -lh "$DIR"/*.step
