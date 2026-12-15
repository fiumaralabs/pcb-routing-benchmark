#!/bin/zsh
# drc.sh <dir> — KiCad DRC (contest flags) + summary
kicad-cli pcb drc --severity-all --schematic-parity --format json -o $1/drc.json $1/c1.kicad_pcb > $1/drc.log 2>&1
python3 - $1/drc.json <<'PY'
import json,sys,collections
d=json.load(open(sys.argv[1]))
v=d.get('violations',[]); u=d.get('unconnected_items',[]); p=d.get('schematic_parity',[])
c=collections.Counter((x['severity'],x['type']) for x in v)
print('unconnected',len(u),'parity',len(p),'errors',sum(n for (s,_),n in c.items() if s=='error'),'warnings',sum(n for (s,_),n in c.items() if s=='warning'))
for k,n in sorted(c.items(), key=lambda kv:-kv[1]): print('  ',n,*k)
PY
