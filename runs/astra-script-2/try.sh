#!/bin/zsh
set -e
export TMPDIR="$PWD/" PYTHONDONTWRITEBYTECODE=1
python3 assign.py
python3 solve.py
./check.sh more
