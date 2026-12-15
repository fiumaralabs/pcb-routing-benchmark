#!/bin/zsh
set -e
export TMPDIR="$PWD/" PYTHONDONTWRITEBYTECODE=1
python3 wiring.py
python3 assign.py
cp work/override.json work/more.json
python3 stitch.py > work/stitch.log
python3 audit.py work/more.json work/stitch.json
./check.sh more stitch silk
