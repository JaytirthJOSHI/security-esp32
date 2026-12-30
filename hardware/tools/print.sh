#!/bin/sh
# Make docs/board-1to1.pdf: the finished board at real size, to print and lay the real parts on.
# Needs the "kc" container from setup.sh, and Node with Playwright.
set -e
cd "$(dirname "$(readlink -f "$0")")"; T=$PWD; H=$(dirname "$T")
X="docker exec -w $H kc kicad-cli pcb export svg --mode-single --page-size-mode 0 --exclude-drawing-sheet --black-and-white"
$X --drill-shape-opt 2 --layers F.Mask -o $T/out/print-pads.svg alarm.kicad_pcb >/dev/null
$X --drill-shape-opt 0 --layers F.Silkscreen,Edge.Cuts -o $T/out/print-ink.svg alarm.kicad_pcb >/dev/null
node print.js out/print-pads.svg out/print-ink.svg "$H"/../docs/board-1to1.pdf
