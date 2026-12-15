#!/bin/bash
# render.sh BOARD OUTDIR -> combined.png, top3d.png (+ per-layer pngs for inspection)
B=$1; O=$2; W=/benchmark/runs/claudemax-tsc-2/work
mkdir -p $O
kicad-cli pcb export svg --layers B.Cu,In4.Cu,In3.Cu,In2.Cu,In1.Cu,F.Cu,F.Silkscreen,Edge.Cuts,F.Fab --mode-single --fit-page-to-board --exclude-drawing-sheet -o $O/combined.svg $B > /dev/null 2>&1
(cd $W && BG=black bun run svg2png.ts $O/combined.svg $O/combined.png 2400)
for L in F.Cu In1.Cu In2.Cu In3.Cu In4.Cu B.Cu; do
  kicad-cli pcb export svg --layers $L,Edge.Cuts --mode-single --fit-page-to-board --exclude-drawing-sheet -o $O/layer_$L.svg $B > /dev/null 2>&1
  (cd $W && BG=black bun run svg2png.ts $O/layer_$L.svg $O/layer_$L.png 1200)
done
kicad-cli pcb render --side top --width 2000 --height 1900 --quality high --background opaque -o $O/top3d.png $B > /dev/null 2>&1
ls $O/*.png | wc -l
