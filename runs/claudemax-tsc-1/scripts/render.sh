#!/bin/zsh
# combined.png (all copper + silk + fab + outline) and top3d.png for a board
W=/benchmark/runs/claudemax-tsc-1
KPY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
PCB=$1; OUTDIR=${2:-$W}
kicad-cli pcb export svg --layers F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Silkscreen,Edge.Cuts,F.Fab --mode-single --fit-page-to-board --exclude-drawing-sheet -o $OUTDIR/combined.svg $PCB >/dev/null 2>&1
$KPY $W/scripts/svg2png.py $OUTDIR/combined.svg $OUTDIR/combined.png 2400 white
kicad-cli pcb render --side top --quality high --width 2000 --height 1900 --zoom 1.0 -o $OUTDIR/top3d.png $PCB >/dev/null 2>&1
ls -la $OUTDIR/combined.png $OUTDIR/top3d.png
