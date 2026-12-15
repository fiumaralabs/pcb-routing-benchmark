export TMPDIR="$PWD/tmp"
kicad-cli pcb drc --severity-all --schematic-parity --format json -o tmp/check.json "$@" out/c1.kicad_pcb 2>>logs/drc.log && python3 check.py
