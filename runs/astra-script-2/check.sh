#!/bin/zsh
set -e
export TMPDIR="$PWD/" PYTHONDONTWRITEBYTECODE=1
KPY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
"$KPY" copper.py "$@" 2>work/build.log || { tail -20 work/build.log; exit 1; }
kicad-cli pcb drc --severity-all --schematic-parity --format json --all-track-errors --refill-zones --save-board -o work/drc.json out/c1.kicad_pcb 2>work/drc.log
python3 summary.py
