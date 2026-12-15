#!/bin/sh
# zoom.sh <board> <layers> <x0> <y0> <w> <h> <out.png>: crop SVG viewBox (board mm coords) and rasterize
cd /benchmark/runs/claudemax-mcp-1
rm -rf /tmp/qz && mkdir -p /tmp/qz
kicad-cli pcb export svg --layers "$2" --mode-single --exclude-drawing-sheet --page-size-mode 0 -o /tmp/qz/z.svg "$1" >/dev/null 2>&1
python3 - "$3" "$4" "$5" "$6" <<'PY'
import re, sys
x0, y0, w, h = map(float, sys.argv[1:5])
s = open('/tmp/qz/z.svg').read()
s = re.sub(r'width="[^"]*"', f'width="{w*60}"', s, count=1)
s = re.sub(r'height="[^"]*"', f'height="{h*60}"', s, count=1)
s = re.sub(r'viewBox="[^"]*"', f'viewBox="{x0} {y0} {w} {h}"', s, count=1)
open('/tmp/qz/z.svg', 'w').write(s)
PY
qlmanage -t -s 1400 -o /tmp/qz /tmp/qz/z.svg >/dev/null 2>&1 && mv /tmp/qz/z.svg.png "$7" && ls -la "$7"
