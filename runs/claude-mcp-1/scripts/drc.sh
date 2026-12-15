#!/bin/zsh
# DRC on a scratch copy (refilled), summary by type
cd "${0:A:h}/.."
mkdir -p scratch; cp hardware/c1/c1.kicad_pcb hardware/c1/c1.kicad_pro scratch/ 2>/dev/null; cp hardware/c1/*.kicad_sch hardware/c1/sym-lib-table hardware/c1/fp-lib-table scratch/ 2>/dev/null
kicad-cli pcb drc --severity-all --schematic-parity --refill-zones --format json -o scratch/drc.json scratch/c1.kicad_pcb >/dev/null 2>&1
python3 - <<'P'
import json,collections
d=json.load(open("scratch/drc.json"))
c=collections.Counter((v["type"],v["severity"]) for v in d["violations"])
for k,v in c.most_common(): print(v,k)
print("unconnected",len(d["unconnected_items"]),"parity",len(d["schematic_parity"]))
for v in d["unconnected_items"][:20]: print("  U", " | ".join(i["description"] for i in v["items"]))
P
