#!/bin/bash
PY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
PYTHONPATH=/benchmark/tools/mcp-pydeps $PY -c "import cairosvg,sys;cairosvg.svg2png(url=sys.argv[1],write_to=sys.argv[2],output_width=int(sys.argv[3]),background_color='white')" "$1" "$2" "${3:-1400}"
