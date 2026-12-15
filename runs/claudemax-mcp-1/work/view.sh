#!/bin/sh
# view.sh <board> <layers> <out.png> [px]: SVG fit-to-board via kicad-cli, rasterized with QuickLook
cd /benchmark/runs/claudemax-mcp-1
rm -rf /tmp/qv && mkdir -p /tmp/qv
kicad-cli pcb export svg --layers "$2" --mode-single --fit-page-to-board --exclude-drawing-sheet -o /tmp/qv/v.svg "$1" >/dev/null 2>&1
qlmanage -t -s ${4:-1600} -o /tmp/qv /tmp/qv/v.svg >/dev/null 2>&1
mv /tmp/qv/v.svg.png "$3" && ls -la "$3"
