#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
python3 tools/pack.py
cli="${CLI:-arduino-cli}"
out="${BUILD_DIR:-/tmp/meditime-release}"
mkdir -p bin/9341
"$cli" compile --fqbn esp32:esp32:esp32 --jobs 4 --build-path "$out" --warnings default MediTime
cp "$out"/MediTime.ino*.bin "$out"/flash_args "$out"/boot_app0.bin "$out"/MediTime.ino.elf "$out"/MediTime.ino.map bin/9341/
