#!/bin/zsh
f=$1; n=${f:t:r}
[ -f frames/$n.svg ] || kicad-cli pcb export svg --layers F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Silkscreen,Edge.Cuts,F.Fab --mode-single --fit-page-to-board --exclude-drawing-sheet -o frames/$n.svg $f >/dev/null 2>&1
