#!/bin/sh
# usage: view.sh <board> <out.png> [layers]  -- svg export + quicklook rasterise, for eyeballing
KC=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
LAY=${3:-F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Silkscreen,Edge.Cuts,F.Fab}
d=$(dirname "$2"); n=$(basename "$2" .png)
$KC pcb export svg --layers "$LAY" --mode-single --fit-page-to-board --exclude-drawing-sheet -o "$d/$n.svg" "$1" >/dev/null 2>&1
qlmanage -t -s ${SZ:-2000} -o "$d" "$d/$n.svg" >/dev/null 2>&1 && mv "$d/$n.svg.png" "$2"
