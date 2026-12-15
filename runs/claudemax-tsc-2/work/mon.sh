#!/bin/bash
cd /benchmark/runs/claudemax-tsc-2/work
date +%T
for f in "$@"; do echo "$(basename $f .log): $(grep -o 'autorouting:end phase [0-9]*\|autorouting:error phase [0-9]*' $f | sed 's/autorouting://' | tr '\n' ';') $(grep progress $f | tail -1 | grep -o '^\[[0-9]*\|"connectionCount":[0-9]*\|"phase":"[^"]*"' | tr '\n' ' ') $(grep -o 'kicad export written' $f)"; done
