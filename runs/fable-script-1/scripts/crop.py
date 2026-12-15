"""zoomed PNG of a board SVG region (board-centre mm). usage: crop.py in.svg x0 y0 x1 y1 out_basename"""
import re, sys, subprocess, os
src, x0, y0, x1, y1, out = sys.argv[1], *map(float, sys.argv[2:6]), sys.argv[6]
s = open(src).read()
m = re.search(r'viewBox="([-\d.]+) ([-\d.]+) ([-\d.]+) ([-\d.]+)"', s)
vx, vy, vw, vh = map(float, m.group(1, 2, 3, 4))
cx, cy = vx + vw / 2, vy + vh / 2                      # board centre (page is fitted to the board)
w, h = x1 - x0, y1 - y0
s = s[:m.start()] + f'viewBox="{cx + x0} {cy + y0} {w} {h}"' + s[m.end():]
s = re.sub(r'width="[^"]+"', f'width="{w * 10}mm"', s, count=1)
s = re.sub(r'height="[^"]+"', f'height="{h * 10}mm"', s, count=1)
open(out + '.svg', 'w').write(s)
subprocess.run(['qlmanage', '-t', '-s', '1600', '-o', os.path.dirname(out) or '.', out + '.svg'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
