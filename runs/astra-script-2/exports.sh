#!/bin/zsh
set -e
export TMPDIR="$PWD/" PYTHONDONTWRITEBYTECODE=1
project=out/c1.kicad_pcb
kicad-cli pcb export pos --side both --format csv --units mm -o out/positions.csv "$project" >work/export-pos.log 2>&1
kicad-cli pcb export gerbers --layers F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts --no-protel-ext --precision 6 --output out/fab-review/ "$project" >work/gerber.log 2>&1
kicad-cli pcb export drill --format excellon --excellon-units mm --excellon-separate-th --output out/fab-review/ "$project" >work/drill.log 2>&1
if [[ -f out/fab-review/c1-NPTH.drl ]] && ! grep -Eq "^T[0-9]+C" out/fab-review/c1-NPTH.drl; then mv out/fab-review/c1-NPTH.drl work/empty-NPTH.drl; fi
python3 preview.py frames/0214.svg combined.png 3960 '#111820'
python3 preview.py frames/0219.svg review/filled-combined.png 3300 '#111820'
for ll in 'F.Cu,F.Silkscreen,Edge.Cuts' 'In1.Cu,Edge.Cuts' 'In2.Cu,Edge.Cuts' 'In3.Cu,Edge.Cuts' 'In4.Cu,Edge.Cuts' 'B.Cu,Edge.Cuts' 'F.Fab,F.Silkscreen,Edge.Cuts'; do
  layer="${ll%%,*}"
  kicad-cli pcb export svg --layers "$ll" --mode-single --fit-page-to-board --exclude-drawing-sheet -o "review/$layer.svg" "$project" >>work/exports.log 2>&1
done
