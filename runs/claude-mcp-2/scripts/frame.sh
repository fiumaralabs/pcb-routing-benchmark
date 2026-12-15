#!/bin/bash
# usage: frame.sh phase "step text" [extra-json-fields]
cd /benchmark/runs/claude-mcp-2
PY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
n=$(ls frames/*.svg 2>/dev/null | wc -l | tr -d ' '); n=$(printf %04d $n)
kicad-cli pcb export svg --layers F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Silkscreen,Edge.Cuts,F.Fab --mode-single --fit-page-to-board --exclude-drawing-sheet -o frames/$n.svg out/c1.kicad_pcb >>log.txt 2>&1
s=$($PY scripts/stats.py out/c1.kicad_pcb 2>>log.txt)
t=$(( $(date +%s) - $(cat .t0) ))
python3 -c "import json,sys;d=json.loads('$s');d.update({'frame':int('$n'),'t':$t,'phase':'$1','step':sys.argv[1]});d.update(json.loads(sys.argv[2] if len(sys.argv)>2 and sys.argv[2] else '{}'));print(json.dumps(d))" "$2" "${3:-}" >> frames/log.jsonl
tail -1 frames/log.jsonl
