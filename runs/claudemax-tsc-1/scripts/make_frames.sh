#!/bin/zsh
# Reconstructed reveal frames for the final board -> frames/NNNN.svg + frames/log.jsonl
W=/benchmark/runs/claudemax-tsc-1
KPY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
RUN=$1; NROUTE=${2:-150}
rm -rf $W/work/framepcb $W/frames; mkdir -p $W/frames
$KPY $W/scripts/frames.py $W/out/c1.kicad_pcb $W/work/framepcb $W/tsc/runs/$RUN.circuit.events.json $NROUTE 2>$W/logs/frames.err | tail -1
mv $W/work/framepcb/log.jsonl $W/frames/log.jsonl
find $W/work/framepcb -name '*.kicad_pcb' | xargs -P 8 -n 1 -I{} $W/scripts/frame_svg.sh {} $W/frames
find $W/frames -name '*.svg' | wc -l
