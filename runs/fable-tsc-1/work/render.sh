#!/bin/zsh
# render.sh <dir> <out.png> [layers] — 2D picture of <dir>/c1.kicad_pcb
L=${3:-F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Silkscreen,Edge.Cuts,F.Fab}
O=${2:a}
kicad-cli pcb export svg --layers $L --mode-single --fit-page-to-board --exclude-drawing-sheet -o /tmp/fable-tsc-1-render.svg $1/c1.kicad_pcb > /dev/null 2>&1
(cd ${0:a:h} && bun svg2png.mjs /tmp/fable-tsc-1-render.svg $O 2000)
