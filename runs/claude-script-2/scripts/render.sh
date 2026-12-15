#!/bin/bash
# render.sh board.kicad_pcb out.png [layers] [dpi]
L=${3:-F.Cu,F.Silkscreen,F.Fab,Edge.Cuts,F.Courtyard}
R=${4:-1200}
rm -rf /tmp/rr; mkdir -p /tmp/rr
kicad-cli pcb export pdf --layers "$L" --mode-single --bg-color "#ffffff" -o /tmp/rr/r.pdf "$1" >/dev/null 2>&1
X=$(python3 -c "print(int(82.5/25.4*$R))"); S=$(python3 -c "print(int(35/25.4*$R))")
pdftocairo -png -r $R -singlefile -x $X -y $(python3 -c "print(int(83.5/25.4*$R))") -W $S -H $S /tmp/rr/r.pdf /tmp/rr/r >/dev/null 2>&1
cp /tmp/rr/r.png "$2"
