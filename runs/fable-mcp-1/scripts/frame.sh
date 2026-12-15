#!/bin/zsh
# usage: frame.sh phase "step" [board] [reconstructed]
W=/benchmark/runs/fable-mcp-1
PY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
cd $W
n=$(printf "%04d" $(( $(ls frames | grep -c '\.svg$') + 1 )))
brd=${3:-$W/out/c1.kicad_pcb}
kicad-cli pcb export svg --layers F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Silkscreen,Edge.Cuts,F.Fab --mode-single --fit-page-to-board --exclude-drawing-sheet -o frames/$n.svg $brd >>logs/frames.log 2>&1
$PY scripts/stat.py $brd $n $1 "$2" $4 2>>logs/pcbnew.log | tee -a frames/log.jsonl
