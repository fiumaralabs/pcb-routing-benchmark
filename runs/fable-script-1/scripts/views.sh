#!/bin/sh
# deliverable images from out/c1.kicad_pcb: top3d.png, layers/*.png, combined.png (2x2 mosaic), combined_pours.png
set -e
cd "$(dirname "$0")/.."
KPY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
CLI=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
ALL=F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Silkscreen,Edge.Cuts,F.Fab
svg() { $CLI pcb export svg --layers "$1" --mode-single --fit-page-to-board --exclude-drawing-sheet -o "$2" "$3" >/dev/null 2>&1; }
$CLI pcb render --side top --width 1800 --height 1700 -o top3d.png out/c1.kicad_pcb >/dev/null 2>&1
for l in F.Cu In1.Cu In2.Cu In3.Cu In4.Cu B.Cu; do
  svg $l,Edge.Cuts layers/$l.svg out/c1.kicad_pcb
  python3 scripts/mosaic.py layers/$l.png layers/$l.svg
done
mkdir -p logs/view/nopour                    # copy with the zones unfilled = routing view (the B.Cu pour hides it otherwise)
$KPY -c "
import pcbnew
b = pcbnew.LoadBoard('out/c1.kicad_pcb')
for z in b.Zones(): z.UnFill()
b.Save('logs/view/nopour/c1.kicad_pcb')" 2> logs/views.err
svg $ALL logs/view/all_nopour.svg logs/view/nopour/c1.kicad_pcb
svg $ALL logs/view/all_pours.svg out/c1.kicad_pcb
svg F.Cu,F.Silkscreen,F.Fab,Edge.Cuts logs/view/top.svg out/c1.kicad_pcb
python3 scripts/mosaic.py combined.png logs/view/all_nopour.svg logs/view/top.svg layers/In3.Cu.svg layers/B.Cu.svg
python3 scripts/mosaic.py combined_pours.png logs/view/all_pours.svg
