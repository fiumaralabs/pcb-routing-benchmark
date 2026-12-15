#!/bin/bash
cd /benchmark/runs/claude-mcp-2
rm -rf /tmp/drcw; mkdir -p /tmp/drcw/c1; cp out/*.kicad_sch out/c1.kicad_pcb out/fp-lib-table out/sym-lib-table /tmp/drcw/c1/; cp hardware/c1/c1.kicad_pro /tmp/drcw/c1/; ln -s $PWD/lib /tmp/drcw/lib
kicad-cli pcb drc --severity-all --schematic-parity --refill-zones --format json -o ${1:-/tmp/drc.json} /tmp/drcw/c1/c1.kicad_pcb >>log.txt 2>&1
python3 - ${1:-/tmp/drc.json} ${2:-0} <<'PY'
import json,collections,sys
d=json.load(open(sys.argv[1]))
c=collections.Counter((v['type'],v['severity']) for v in d['violations'])
print(c.most_common()); print('unconnected',len(d['unconnected_items']),'parity',len(d['schematic_parity']))
n=0
for v in d['violations']:
    if v['severity']=='error' and n<int(sys.argv[2]):
        n+=1; print(v['type'],v['description'],[(i['description'],i['pos']) for i in v['items']][:2])
PY
