#!/bin/bash
# rank.sh RUN... -> unconnected count after import+refill (no DRC)
KPY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
W=/benchmark/runs/claudemax-tsc-2
cd $W/work; mkdir -p rank
for R in "$@"; do
  ( $KPY import_to_kicad.py runs/$R/tscircuit_export.kicad_pcb runs/$R/pinmap.json $W/hardware/c1/c1.kicad_pcb rank/$R.kicad_pcb --refill > /dev/null 2>&1 \
    && echo "$R $($KPY metrics.py rank/$R.kicad_pcb 2>/dev/null | python3 -c 'import json,sys; d=json.load(sys.stdin); print("unconnected", d["unconnected"], "vias", d["vias"], "len", d["track_len_mm"], "decap", d["decap_median_mm"])')" ) &
done; wait
