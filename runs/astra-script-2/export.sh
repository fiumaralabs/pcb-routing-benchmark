#!/bin/zsh
set -e
export TMPDIR="$PWD/" PYTHONDONTWRITEBYTECODE=1
kicad-cli pcb export svg --layers "${1:-F.Cu,F.Silkscreen,Edge.Cuts,F.Fab}" --mode-single --fit-page-to-board --exclude-drawing-sheet -o work/look.svg out/c1.kicad_pcb 2>work/export.log || { tail -4 work/export.log; exit 1; }
python3 preview.py work/look.svg work/look.png 1350
