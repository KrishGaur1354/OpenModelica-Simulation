#!/usr/bin/env bash
# build_model.sh — compiles the TwoConnectedTanks model using omc.
# prerequisites: openmodelica must be installed (omc on PATH).
# usage: bash scripts/build_model.sh

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
MODEL_DIR="$PROJECT_DIR/model"

echo "==> checking for omc..."
if ! command -v omc &>/dev/null; then
    echo "ERROR: omc not found. install openmodelica first."
    echo "see README.md for installation instructions."
    exit 1
fi

echo "==> compiling TwoConnectedTanks model..."
cd "$MODEL_DIR"
omc "$SCRIPT_DIR/build_model.mos"

# omc produces the executable in the current directory
if [ -f "$MODEL_DIR/TwoConnectedTanks" ]; then
    chmod +x "$MODEL_DIR/TwoConnectedTanks"
    echo "==> build successful!"
    echo "    executable: $MODEL_DIR/TwoConnectedTanks"
    echo "    run with:   ./model/TwoConnectedTanks -override=startTime=0,stopTime=4"
else
    echo "ERROR: compilation failed. check omc output above."
    exit 1
fi
