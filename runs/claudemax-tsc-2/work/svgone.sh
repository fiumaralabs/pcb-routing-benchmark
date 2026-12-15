#!/bin/bash
# svgone.sh BOARD -> ../frames/<name>.svg (brief's frame layer set)
W=/benchmark/runs/claudemax-tsc-2
kicad-cli pcb export svg --layers F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Silkscreen,Edge.Cuts,F.Fab --mode-single --fit-page-to-board --exclude-drawing-sheet -o $W/frames/$(basename $1 .kicad_pcb).svg $1 > /dev/null 2>&1
