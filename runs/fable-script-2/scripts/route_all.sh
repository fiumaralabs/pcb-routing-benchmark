#!/bin/sh
# usage: route_all.sh  -- prerouted board + tmp/fr/c1.ses -> routed, poured, GND-fixed, finished out/c1.kicad_pcb + DRC summary
cd "$(dirname "$0")/.."
PY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
scripts/reset_steps.sh $(cat tmp/pre_frames)
cp tmp/prerouted.kicad_pcb out/c1.kicad_pcb
for s in fr_import unpad pour gndfix finish; do $PY scripts/$s.py 2>logs/$s.err || { echo "$s FAILED"; grep -B2 -A8 Traceback logs/$s.err | tail -20; exit 1; }; done
scripts/drc.sh
