#!/bin/zsh
# eval.sh RUN — import a finished tscircuit run into c_RUN/ (project files beside), then KiCad DRC + metrics (checks only)
cd ${0:a:h}/..
KPY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
d=c_$1; mkdir -p $d; cp out/c1.kicad_pro out/c1.kicad_prl out/*.kicad_sch out/fp-lib-table out/sym-lib-table $d/
$KPY work/import_kicad.py work/$1.json hardware/c1/c1.kicad_pcb $d/c1.kicad_pcb 2> $d/import.log > $d/import.json; cat $d/import.json
work/drc.sh $d
$KPY work/metrics.py $d/c1.kicad_pcb 2> $d/metrics.log > $d/metrics.json
python3 -c "
import json; m=json.load(open('$d/metrics.json')); print({k:m[k] for k in ('vias','track_length_mm','decoupling_median_mm','outside_keepin')})
for n,v in m['rf'].items(): print('  ', n.split('/')[-1], 'vias', v['vias'], 'len', v['length_mm'], v['widths'], v['layers'])"
