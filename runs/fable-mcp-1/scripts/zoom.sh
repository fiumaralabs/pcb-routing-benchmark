#!/bin/zsh
# usage: zoom.sh x1 y1 x2 y2 [layers] [board] [px]  -> tmp/zoom.png (board mm coords), read-only preview
W=/benchmark/runs/fable-mcp-1
cd $W; L=${5:-F.Cu,In2.Cu,In4.Cu,B.Cu,Edge.Cuts}; B=${6:-out/c1.kicad_pcb}; PX=${7:-2000}
kicad-cli pcb export svg --layers $L --mode-single --fit-page-to-board --exclude-drawing-sheet -o tmp/z.svg $B >>logs/pcbnew.log 2>&1
python3 - "$1" "$2" "$3" "$4" <<'PY'
import re,sys
x1,y1,x2,y2=map(float,sys.argv[1:5])
s=open('tmp/z.svg').read()
w,h=x2-x1,y2-y1
s=re.sub(r'width="[\d.]+mm" height="[\d.]+mm" viewBox="[^"]+"',f'width="1000px" height="{1000*h/w:.0f}px" viewBox="{x1-83.5:.4f} {y1-84.5:.4f} {w:.4f} {h:.4f}"',s,count=1)
open('tmp/zoom.svg','w').write(s)
PY
qlmanage -t -s $PX -o tmp tmp/zoom.svg >/dev/null 2>&1; mv tmp/zoom.svg.png tmp/zoom.png
