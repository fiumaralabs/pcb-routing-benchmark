#!/bin/sh
# usage: frame.sh NNNN  -- export one step snapshot to frames/NNNN.svg (the contest's mandated export)
cd "$(dirname "$0")/.."
/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli pcb export svg --layers F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Silkscreen,Edge.Cuts,F.Fab --mode-single --fit-page-to-board --exclude-drawing-sheet -o frames/$1.svg tmp/steps/$1.kicad_pcb >> logs/frames.out 2>&1
