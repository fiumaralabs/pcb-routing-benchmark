#!/bin/zsh
# import SES -> shrink router vias -> pours + stitching -> DRC clean -> report
W=/benchmark/runs/claude-script-1
PY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
cd $W; D=$1
cp $D/fan.kicad_pcb out/c1.kicad_pcb
$PY scripts/import_ses.py $D/c1.ses 2>/dev/null
$PY - 2>/dev/null <<'PYEOF'
import sys; sys.path.insert(0,'scripts')
from common import *
b=pcbnew.LoadBoard(PCB)
for t in b.GetTracks():
    if t.Type()==pcbnew.PCB_VIA_T and t.GetWidth(pcbnew.F_Cu)==mm(0.35): t.SetWidth(mm(0.3))
pcbnew.SaveBoard(PCB,b)
PYEOF
cp out/c1.kicad_pcb out/routed.kicad_pcb
$PY scripts/post.py 2>/dev/null | grep -v leak
$PY scripts/drc_clean.py 2>/dev/null | grep -v leak
kicad-cli pcb drc --severity-all --schematic-parity --format json -o $W/drc.json out/c1.kicad_pcb >/dev/null 2>&1
python3 - <<'PYEOF'
import json,collections;d=json.load(open('drc.json'))
print('unconnected',len(d['unconnected_items']),'parity',len(d['schematic_parity']))
c=collections.Counter((v['type'],v['severity']) for v in d['violations']);print(c)
for v in d['violations']:
    if v['severity']!='error': continue
    print(v['type'],'|',v['description'][:80]);[print('    ',i['description'][:90],i['pos']) for i in v['items']]
PYEOF
