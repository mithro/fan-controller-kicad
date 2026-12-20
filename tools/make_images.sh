#!/bin/sh
# SPDX-License-Identifier: Apache-2.0
# Makes the plots and README images from the KiCad files:
#   fan-controller.pdf, fan-controller-pcb.pdf, docs/svg/*.svg and docs/images/*.png
# Needs kicad-cli (KiCad 9), pdftoppm and pdfunite (poppler) and Python 3 with Pillow.
# To use KiCad's Docker image instead of a local install, run from the repo root with
#   KICAD_CLI="docker run --rm -v $PWD:/w -w /w kicad/kicad:9.0 kicad-cli" tools/make_images.sh
set -e
cd "$(dirname "$0")/.."
KICAD_CLI=${KICAD_CLI:-kicad-cli}
mkdir -p build docs/svg docs/images

# schematic: PDF, one SVG per sheet, PNGs of the two board sheets
$KICAD_CLI sch export pdf -o fan-controller.pdf fan-controller.kicad_sch
$KICAD_CLI sch export svg -o build/svg fan-controller.kicad_sch
cp build/svg/fan-controller.svg docs/svg/overview.svg
cp "build/svg/fan-controller-Power board.svg" docs/svg/power-board.svg
cp "build/svg/fan-controller-Display board.svg" docs/svg/display-board.svg
pdftoppm -r 150 -png -f 2 -l 2 -singlefile fan-controller.pdf docs/images/schematic-power
pdftoppm -r 150 -png -f 3 -l 3 -singlefile fan-controller.pdf docs/images/schematic-display

# PCB: two-page PDF (component side, then solder side seen from below) and 3D renders
$KICAD_CLI pcb export pdf --mode-single -l F.Cu,F.SilkS,F.Fab,Edge.Cuts -o build/pcb-f.pdf fan-controller.kicad_pcb
$KICAD_CLI pcb export pdf --mode-single --mirror -l B.Cu,B.SilkS,B.Fab,Edge.Cuts -o build/pcb-b.pdf fan-controller.kicad_pcb
pdfunite build/pcb-f.pdf build/pcb-b.pdf fan-controller-pcb.pdf
$KICAD_CLI pcb render --side top --width 1800 --height 1000 --quality high --background opaque -o build/top.png fan-controller.kicad_pcb
$KICAD_CLI pcb render --side bottom --width 1800 --height 1000 --quality high --background opaque -o build/bottom.png fan-controller.kicad_pcb
python3 - <<'PY'
from PIL import Image
Image.open("build/top.png").crop((380, 80, 1390, 905)).save("docs/images/pcb-top.png")
Image.open("build/bottom.png").crop((670, 80, 1385, 520)).save("docs/images/pcb-power-solder-side.png")
im = Image.open("docs/overlay/power-solder-side.png").convert("RGB")
im.thumbnail((1400, 1400))
im.save("docs/images/overlay-power-solder-side-small.jpg", quality=85)
PY
