#!/bin/zsh
# render a circuit json preview to PNG
bun preview.ts runs/$1.circuit.json runs/$1.svg && /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 ../scripts/svg2png.py runs/$1.svg runs/$1.png ${2:-900}
