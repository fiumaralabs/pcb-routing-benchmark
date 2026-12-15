#!/bin/zsh
# usage: frame.sh phase step  -> exports frames/NNNN.svg + log line
cd "${0:A:h}/.."
B=hardware/c1/c1.kicad_pcb
n=$(ls frames/*.svg 2>/dev/null | wc -l | tr -d ' '); n=$((n+1)); f=$(printf "%04d" $n)
kicad-cli pcb export svg --layers F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Silkscreen,Edge.Cuts,F.Fab --mode-single --fit-page-to-board --exclude-drawing-sheet -o frames/$f.svg $B >/dev/null 2>>logs_frames.txt
stats=$(/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 scripts/stats.py $B 2>/dev/null)
t=$(( $(date +%s) - $(cat .t0) ))
echo "{\"frame\": $n, \"t\": $t, \"phase\": \"$1\", \"step\": \"$2\", $stats}" >> frames/log.jsonl
echo "frame $f $stats"
