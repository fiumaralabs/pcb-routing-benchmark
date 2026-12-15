#!/bin/zsh
# tscircuit circuit JSON -> KiCad export -> import onto input board -> DRC summary
# usage: pipeline.sh <run-name> [out.kicad_pcb]
set -e
W=/benchmark/runs/claudemax-tsc-1
KPY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
R=$1; OUT=${2:-$W/work/$R/c1.kicad_pcb}
mkdir -p $(dirname $OUT)
[ "$OUT" = "$W/out/c1.kicad_pcb" ] || for f in $W/out/*.kicad_pro $W/out/*.kicad_sch $W/out/fp-lib-table $W/out/sym-lib-table; do cp $f $(dirname $OUT)/; done
[ -e $(dirname $OUT)/models ] || ln -s $W/out/models $(dirname $OUT)/models
(cd $W/tsc && bun export.ts runs/$R.circuit.json $W/out-tsc/$R.kicad_pcb >/dev/null)
$KPY $W/scripts/import_tsc.py $W/hardware/c1/c1.kicad_pcb $W/out-tsc/$R.kicad_pcb $W/tsc/runs/$R.circuit.netmap.json $OUT 2>$W/logs/import-$R.err | tail -2
kicad-cli pcb drc --severity-all --schematic-parity --format json -o $(dirname $OUT)/drc.json $OUT >/dev/null 2>&1
python3 $W/scripts/drcsum.py $(dirname $OUT)/drc.json
