#!/bin/zsh
# Full pipeline: placement -> pre-route -> Freerouting -> post -> DRC/renders. Run from the workdir.
set -e
PY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
K=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
JAVA=../../tools/jdk25/Contents/Home/bin/java; FR=../../tools/freerouting-2.6.0.jar
S=out/stages
step=${1:-all}
if [[ $step == all || $step == place ]]; then
  python3 scripts/trim_frames.py -1
  $PY scripts/place.py $S/c1_parked.kicad_pcb $S/c1_placed.kicad_pcb frames 2>/dev/null | grep -v swig
  $PY scripts/route_pre.py $S/c1_placed.kicad_pcb $S/c1_prerouted.kicad_pcb frames 2>/dev/null | grep -v swig
  $PY -c "import sys; sys.path.insert(0,'scripts'); from common import *; pcbnew.ExportSpecctraDSN(load('$S/c1_prerouted.kicad_pcb'), '$S/c1_kicad_export.dsn')" 2>/dev/null
  python3 scripts/dsn_tweak.py $S/c1_kicad_export.dsn $S/c1_fr.dsn
fi
if [[ $step == all || $step == route ]]; then
  (cd $S && ../../$JAVA -jar ../../$FR -de c1_fr.dsn -do c1_fr.ses --router.autorouter.max_passes=30 \
      --router.max_threads=12 --gui.enabled=false > freerouting.log 2>&1)
  grep -E "Auto-routing stage completed|Optimization stage completed" $S/freerouting.log | cut -c1-160
  $PY scripts/import_ses.py $S/c1_prerouted.kicad_pcb $S/c1_fr.ses $S/c1_routed.kicad_pcb 2>/dev/null | grep -v swig
fi
if [[ $step == all || $step == post ]]; then
  python3 scripts/trim_frames.py $(( $(ls frames/*.svg | wc -l) - 1 ))
  $PY scripts/frames_reveal.py $S/c1_prerouted.kicad_pcb $S/c1_routed.kicad_pcb 2>/dev/null | grep -v swig
  $PY scripts/post.py $S/c1_routed.kicad_pcb out/c1.kicad_pcb frames 2>/dev/null | grep -v swig
  $K pcb drc --severity-all --schematic-parity --format json -o drc.json out/c1.kicad_pcb >/dev/null 2>&1
  $K pcb drc --severity-all --schematic-parity --format report -o drc.rpt out/c1.kicad_pcb >/dev/null 2>&1
  python3 -c "import json; d=json.load(open('drc.json')); print('DRC violations', len(d['violations']), 'unconnected', len(d['unconnected_items']), 'parity', len(d['schematic_parity']))"
fi
