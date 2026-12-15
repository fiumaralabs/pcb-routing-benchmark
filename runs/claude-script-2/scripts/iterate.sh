#!/bin/bash
# iterate.sh in.kicad_pcb nets.txt tag  -> ../work/legal_<tag>.kicad_pcb ; prints unrouted + trapped
set -e
cd "$(dirname "$0")"
PY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
J=/benchmark/tools/jdk25/Contents/Home/bin/java
W=../work
$PY rip.py $1 $2 $W/rip_$3.kicad_pcb $W/rip_$3.dsn $4 2>&1 | grep ripped
timeout 400 $J -jar ../../../tools/freerouting-2.6.0.jar -de $W/rip_$3.dsn -do $W/rip_$3.ses -mp 30 --gui.enabled=false > $W/fr_$3.log 2>&1 || true
grep -E "Optimization stage completed" $W/fr_$3.log | grep -oE "incomplete connections: [0-9]+" | tail -1 || true
$PY -c "
import pcbnew
b=pcbnew.LoadBoard('$W/rip_$3.kicad_pcb')
assert pcbnew.ImportSpecctraSES(b,'$W/rip_$3.ses')
pcbnew.SaveBoard('$W/rr_$3.kicad_pcb',b)" 2>/dev/null
$PY legalize.py $W/rr_$3.kicad_pcb $W/legal_$3.kicad_pcb 2>&1 | grep -E "violating|fixed|dropped"
cp $W/trapped.txt $W/trapped_$3.txt; echo "trapped: $(wc -l < $W/trapped_$3.txt)"
