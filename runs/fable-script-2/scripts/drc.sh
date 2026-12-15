#!/bin/sh
# usage: drc.sh [board] -> tmp/drc.json + summary
cd "$(dirname "$0")/.."
KC=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
$KC pcb drc --severity-all --schematic-parity --format json -o tmp/drc.json ${1:-out/c1.kicad_pcb} >logs/drc.out 2>&1
python3 - <<'P'
import json, collections
d = json.load(open("tmp/drc.json"))
c = collections.Counter((v["type"], v["severity"]) for v in d["violations"])
print("violations", len(d["violations"]), "errors", sum(1 for v in d["violations"] if v["severity"] == "error"), "unconnected", len(d["unconnected_items"]), "parity", len(d["schematic_parity"]))
for k, n in c.most_common(): print("  ", n, k)
P
