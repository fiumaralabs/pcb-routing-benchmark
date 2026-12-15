#!/bin/bash
# zoom.sh board out.png x0 y0 size(mm, board-relative) [layers]
L=${6:-F.Cu,In2.Cu,In3.Cu,In4.Cu,Edge.Cuts,F.Fab}
R=$(python3 -c "print(int(1400/($5/25.4)))")
kicad-cli pcb export pdf --layers "$L" --mode-single --bg-color "#ffffff" -o /tmp/z.pdf "$1" >/dev/null 2>&1
pdftocairo -png -r $R -singlefile -x $(python3 -c "print(int((100+$3)/25.4*$R))") -y $(python3 -c "print(int((100+$4)/25.4*$R))") -W 1400 -H 1400 /tmp/z.pdf /tmp/z >/dev/null 2>&1
cp /tmp/z.png "$2"
