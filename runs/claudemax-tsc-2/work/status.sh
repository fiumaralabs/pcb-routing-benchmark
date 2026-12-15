#!/bin/bash
cd /benchmark/runs/claudemax-tsc-2/work
date +%T
for v in "$@"; do echo "$v: $(grep progress runs/$v.log | tail -1 | grep -o '^\[[0-9.]*s\]\|"connectionCount":[0-9]*\|"progress":[0-9.]*\|"phase":"[^"]*"' | tr '\n' ' ') $(grep -o 'kicad export written' runs/$v.log) $(grep -m1 -o 'AutorouterError: .\{0,90\}' runs/$v.log)"; done
