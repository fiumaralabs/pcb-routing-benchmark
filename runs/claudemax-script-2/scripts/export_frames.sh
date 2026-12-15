#!/bin/zsh
# frames_src/NNNN.kicad_pcb -> frames/NNNN.svg (parallel), copy log
cd /benchmark/runs/claudemax-script-2
mkdir -p frames
find frames_src -name '*.kicad_pcb' | sort | xargs -P 10 -n 1 ./scripts/export_one.sh
cp frames_src/log.jsonl frames/log.jsonl
find frames -name '*.svg' | wc -l
