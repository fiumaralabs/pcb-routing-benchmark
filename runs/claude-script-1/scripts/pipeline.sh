#!/bin/zsh
# place -> RF -> zones -> fanout -> DSN -> freerouting
set -e
W=/benchmark/runs/claude-script-1
PY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
cd $W
CLR=${1:-130}; D=${2:-fr3}
$PY scripts/place.py > /tmp/place.out 2>/dev/null
$PY scripts/route_rf.py 2>/dev/null
$PY scripts/zones.py 2>/dev/null
mkdir -p $D
$PY scripts/fanout.py out/c1.kicad_pcb $D/fan.kicad_pcb 2>/dev/null
cp out/c1.kicad_pro $D/fan.kicad_pro
$PY -c "import pcbnew; b=pcbnew.LoadBoard('$D/fan.kicad_pcb'); pcbnew.ExportSpecctraDSN(b,'$D/c1.dsn')" 2>/dev/null
sed -i "" "s/(clearance 100)/(clearance $CLR)/; s/\(circle [A-Za-z0-9.]*Cu\) 300)/\1 350)/" $D/c1.dsn
cd $D; rm -f fin.txt
timeout 1500 $W/../../tools/jdk25/Contents/Home/bin/java -Djava.awt.headless=true -jar $W/../../tools/freerouting-2.6.0.jar -de c1.dsn -do c1.ses -mp 30 -mt 8 > fr.log 2>&1
echo done > fin.txt
