#!/bin/zsh
# usage: check.sh <tag>   import runs/<tag>/circuit.json -> ../out/c1.kicad_pcb, KiCad DRC, metrics
set -e
cd "$(dirname "$0")"
PY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
$PY imp.py runs/$1/circuit.json runs/$1/pinmap.json ../input/hardware/c1/c1.kicad_pcb ../out/c1.kicad_pcb 2>> ../logs/imp.err
/opt/homebrew/bin/kicad-cli pcb drc --severity-all --schematic-parity --format json -o runs/$1/drc.json ../out/c1.kicad_pcb > ../logs/drc.out 2>> ../logs/drc.err || true
cp ../out/c1.kicad_pcb runs/$1/c1.kicad_pcb
$PY metrics.py runs/$1/c1.kicad_pcb runs/$1/drc.json runs/$1/pinmap.json runs/$1/metrics.json 2>> ../logs/metrics.err
