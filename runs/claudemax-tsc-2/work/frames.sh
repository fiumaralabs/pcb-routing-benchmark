#!/bin/bash
# frames.sh FINAL_BOARD ORDER_JSON N_ROUTE T_PLACE T_ROUTE -> ../frames/NNNN.svg + log.jsonl (reconstructed reveal)
set -e
W=/benchmark/runs/claudemax-tsc-2
KPY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
T=$W/work/frames_tmp; rm -rf $T; mkdir -p $T
$KPY $W/work/frames.py "$1" "$2" $T "$3" "$4" "$5" 2> $W/logs/frames_py.log
rm -rf $W/frames; mkdir -p $W/frames
ls $T/boards/*.kicad_pcb | xargs -P 10 -n 1 $W/work/svgone.sh
cp $T/plan.jsonl $W/frames/log.jsonl
ls $W/frames/*.svg | wc -l
