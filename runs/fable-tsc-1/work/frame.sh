#!/bin/zsh
# frame.sh NNNN phase t RUN "step text" [import args...] -> frames/NNNN.svg + frames/NNNN.json (its log.jsonl line)
# Reveal frame = the tscircuit result imported only up to a given part / trace (import_kicad.py parts= / upto=).
set -e
cd ${0:a:h}/..
n=$1 phase=$2 t=$3 run=$4 step=$5; shift 5
d=frames/tmp/$n; mkdir -p $d
KPY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
j=$($KPY work/import_kicad.py work/$run.json hardware/c1/c1.kicad_pcb $d/c1.kicad_pcb "$@" 2> $d/import.log)
kicad-cli pcb export svg --layers F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Silkscreen,Edge.Cuts,F.Fab --mode-single --fit-page-to-board --exclude-drawing-sheet -o frames/$n.svg $d/c1.kicad_pcb > $d/svg.log 2>&1
python3 -c "import json,sys; j=json.loads(sys.argv[1]); print(json.dumps({'frame':int(sys.argv[2]),'t':float(sys.argv[3]),'phase':sys.argv[4],'step':sys.argv[5],'placed':j['placed'],'vias':j['vias'],'unrouted':j['unrouted'],'reconstructed':True}))" "$j" $n $t $phase "$step" > frames/$n.json
rm -rf $d
