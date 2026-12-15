#!/bin/zsh
# final.sh RUN — put the chosen tscircuit run onto the input board (out/), then DRC, metrics and renders
set -e
cd ${0:a:h}/..
KPY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
$KPY work/import_kicad.py work/$1.json hardware/c1/c1.kicad_pcb out/c1.kicad_pcb 2> logs/import-final.log | tee logs/import-final.json
work/drc.sh out | tee logs/drc-final.txt
mv out/drc.json drc.json; mv out/drc.log logs/drc-final.log
$KPY work/metrics.py out/c1.kicad_pcb 2> logs/metrics.log > logs/metrics.json
L=B.Cu,In4.Cu,In3.Cu,In2.Cu,In1.Cu,F.Cu,F.Silkscreen,Edge.Cuts,F.Fab  # top copper drawn last
mkdir -p nz; $KPY work/import_kicad.py work/$1.json hardware/c1/c1.kicad_pcb nz/c1.kicad_pcb zones=0 > logs/import-nz.json 2> logs/import-nz.log
work/render.sh nz combined.png $L          # same board without the GND pour fills, so the routing on all six layers is visible
work/render.sh out combined_pours.png $L   # the delivered board, pours filled
rm -rf nz
kicad-cli pcb render --side top --quality high --width 2000 --height 1900 --zoom 0.9 -o top3d.png out/c1.kicad_pcb > logs/render3d.log 2>&1
ls -la out/c1.kicad_pcb drc.json combined.png top3d.png
