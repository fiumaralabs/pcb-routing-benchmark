#!/bin/bash
# finalize.sh RUNTAG CFG -> out/c1.kicad_pcb, drc.json, combined.png, top3d.png, frames/
set -e
R=$1; CFG=$2
W=/benchmark/runs/claudemax-tsc-2
KPY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
cd $W/work
$KPY import_to_kicad.py runs/$R/tscircuit_export.kicad_pcb runs/$R/pinmap.json $W/hardware/c1/c1.kicad_pcb $W/out/c1.kicad_pcb --refill 2> $W/logs/import_final.log
kicad-cli pcb drc --severity-all --schematic-parity --format json -o $W/drc.json $W/out/c1.kicad_pcb > $W/logs/drc_final.log 2>&1 || true
kicad-cli pcb drc --severity-all --schematic-parity --format report -o $W/work/drc_final.rpt $W/out/c1.kicad_pcb > /dev/null 2>&1 || true
$KPY metrics.py $W/out/c1.kicad_pcb $W/work/final_metrics.json 2>/dev/null > /dev/null
./render.sh $W/out/c1.kicad_pcb $W/work/final_render > /dev/null
cp final_render/combined.png $W/combined.png; cp final_render/top3d.png $W/top3d.png
echo done
