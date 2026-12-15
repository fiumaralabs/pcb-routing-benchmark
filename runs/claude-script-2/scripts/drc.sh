#!/bin/bash
# drc.sh board.kicad_pcb out.json  (copies into out/ as c1.kicad_pcb so project rules apply)
cd "$(dirname "$0")/../out"
[ "$(realpath "$1")" != "$(realpath c1.kicad_pcb)" ] && cp "$1" c1.kicad_pcb
kicad-cli pcb drc --severity-all --schematic-parity --format json -o "$2" c1.kicad_pcb >/dev/null 2>&1
python3 - "$2" <<'PY'
import json,collections,sys
d=json.load(open(sys.argv[1]))
print("unconnected",len(d.get('unconnected_items',[])),"parity",len(d.get('schematic_parity',[])))
print(collections.Counter((v['severity'],v['type']) for v in d['violations']))
for u in d.get('unconnected_items',[]): print(' U', [i['description'][:70] for i in u['items']])
PY
