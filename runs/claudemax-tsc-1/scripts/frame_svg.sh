#!/bin/sh
# one frame board -> frames/NNNN.svg (layer set from the brief)
n=$(basename "$1" .kicad_pcb)
kicad-cli pcb export svg --layers F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Silkscreen,Edge.Cuts,F.Fab --mode-single --fit-page-to-board --exclude-drawing-sheet -o "$2/$n.svg" "$1" >/dev/null 2>&1
