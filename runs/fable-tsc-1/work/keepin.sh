#!/bin/zsh
# keepin.sh sw/v056 — import a pack-only run (no zones) and print courtyard overhang beyond the keep-in
cd ${0:a:h}/..
KPY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
d=work/chk/${1//\//_}; mkdir -p $d
$KPY work/import_kicad.py work/$1.json hardware/c1/c1.kicad_pcb $d/c1.kicad_pcb zones=0 > $d/import.json 2> $d/import.log && $KPY work/keepin.py $d/c1.kicad_pcb 2>> $d/import.log
