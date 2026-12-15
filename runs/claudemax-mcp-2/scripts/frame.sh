#!/bin/zsh
# usage: frame.sh <phase> <step> [extra-json]
W=/benchmark/runs/claudemax-mcp-2
/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 $W/scripts/frame.py $W/out/c1.kicad_pcb "$1" "$2" "${3:-{\}}" 2>>$W/logs/pcbnew-frame.log
