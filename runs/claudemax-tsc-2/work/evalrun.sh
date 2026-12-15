#!/bin/bash
# evalrun.sh RUN [import flags]: import tscircuit result onto the input board, DRC (+parity), metrics
set -e
R=$1; shift
W=/benchmark/runs/claudemax-tsc-2
KPY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
cd $W/work
P=proj_$R; rm -rf $P; mkdir -p $P
for f in $W/out/*; do n=$(basename $f); [ "$n" = "c1.kicad_pcb" ] && continue; cp -R $f $P/; done
$KPY import_to_kicad.py runs/$R/tscircuit_export.kicad_pcb runs/$R/pinmap.json $W/hardware/c1/c1.kicad_pcb $P/c1.kicad_pcb "$@" 2> $W/logs/import_$R.log
kicad-cli pcb drc --severity-all --schematic-parity --format json -o $P/drc.json $P/c1.kicad_pcb > $W/logs/drc_$R.log 2>&1 || true
python3 - $P/drc.json <<'PY'
import json, sys, collections
d = json.load(open(sys.argv[1]))
v = d.get("violations", [])
c = collections.Counter((x["severity"], x["type"]) for x in v)
print("unconnected:", len(d.get("unconnected_items", [])), "parity:", len(d.get("schematic_parity", [])), "violations:", len(v))
for k, n in c.most_common(): print("  ", n, k)
PY
$KPY metrics.py $P/c1.kicad_pcb $P/metrics.json 2>/dev/null | python3 -c "import json,sys; d=json.load(sys.stdin); print({k: d[k] for k in ('decap_median_mm','tracks','track_len_mm','vias','unconnected','rf_pad_distance_mm')}); print({k: v for k, v in d['rf_copper'].items()})"
