# render board region to PNG (read-only): crop.py layers x0 y0 x1 y1 out.png [scale px/mm]
import sys, subprocess, re, cairosvg, io
from PIL import Image
W = "/benchmark/runs/claudemax-mcp-2"
layers, x0, y0, x1, y1, out = sys.argv[1], *map(float, sys.argv[2:6]), sys.argv[6]
s = float(sys.argv[7]) if len(sys.argv) > 7 else 60
svg = W + "/logs/_crop.svg"
subprocess.run(["/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli", "pcb", "export", "svg", "--layers", layers, "--mode-single",
                "--exclude-drawing-sheet", "-o", svg, W + "/out/c1.kicad_pcb"], check=True, capture_output=True)
t = open(svg).read()
m = re.search(r'viewBox="([-\d.]+) ([-\d.]+) ([-\d.]+) ([-\d.]+)"', t); vx, vy, vw, vh = map(float, m.groups())
wm = re.search(r'width="([\d.]+)mm"', t); scale_unit = vw / float(wm.group(1))  # svg units per mm
t = t.replace(m.group(0), "viewBox=\"%f %f %f %f\"" % (x0 * scale_unit, y0 * scale_unit, (x1 - x0) * scale_unit, (y1 - y0) * scale_unit))
t = re.sub(r'width="[\d.]+mm"', 'width="%fmm"' % (x1 - x0), t, 1); t = re.sub(r'height="[\d.]+mm"', 'height="%fmm"' % (y1 - y0), t, 1)
png = cairosvg.svg2png(bytestring=t.encode(), output_width=int((x1 - x0) * s), background_color="white")
open(out, "wb").write(png)
