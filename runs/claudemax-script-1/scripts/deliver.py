# Renders for the deliverables (system python3 with PIL): combined.png tile sheet + top3d.png.
# usage: python3 deliver.py <final.kicad_pcb> <traces_only.kicad_pcb>
import os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont
WD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
K = "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"
final, traces = sys.argv[1], sys.argv[2]
tmp = tempfile.mkdtemp(prefix="cm1_")

def svg_png(board, layers, name, px=1400):
    svg = os.path.join(tmp, name + ".svg")
    subprocess.run([K, "pcb", "export", "svg", "--layers", layers, "--mode-single", "--fit-page-to-board",
                    "--exclude-drawing-sheet", "-o", svg, board], capture_output=True, check=True)
    subprocess.run(["qlmanage", "-t", "-s", str(px), "-o", tmp, svg], capture_output=True, check=True)
    im = Image.open(svg + ".png").convert("RGB")
    # qlmanage pads to a square: crop to the non-white drawing
    g = im.convert("L").point(lambda v: 255 if v < 250 else 0)
    return im.crop(g.getbbox())

tiles = [("All copper layers, traces only (pours hidden)", traces,
          "F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Silkscreen,Edge.Cuts,F.Fab")]
for L, desc in (("F.Cu", "F.Cu  parts, RF50 GCPW, GND pour"), ("In1.Cu", "In1.Cu  solid GND (RF reference)"),
                ("In2.Cu", "In2.Cu  signals + GND fill"), ("In3.Cu", "In3.Cu  signals + GND fill"),
                ("In4.Cu", "In4.Cu  solid GND"), ("B.Cu", "B.Cu  J20 lands + GND")):
    tiles.append((desc, final, L + ",Edge.Cuts,F.Fab"))
imgs = [(d, svg_png(b, l, "t%d" % i)) for i, (d, b, l) in enumerate(tiles)]
r3d = os.path.join(WD, "top3d.png")
subprocess.run([K, "pcb", "render", "--side", "top", "--width", "1800", "--height", "1700", "--quality", "high",
                "--preset", "follow_pcb_editor", "--use-board-stackup-colors", "--background", "opaque",
                "-o", r3d, final], capture_output=True)
imgs.append(("3D top (DNP parts hidden)", Image.open(r3d).convert("RGB")))
W = 900
cells = []
for d, im in imgs:
    s = W / im.width
    cells.append((d, im.resize((W, int(im.height * s)), Image.LANCZOS)))
H = max(c[1].height for c in cells) + 50
sheet = Image.new("RGB", (W * 4 + 50, H * 2 + 60), "white")
dr = ImageDraw.Draw(sheet)
try:
    font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 26)
except OSError:
    font = ImageFont.load_default()
dr.text((10, 10), "SOM-C1  33 x 31 mm, 6 layers - claudemax-script-1", fill="black", font=font)
for i, (d, im) in enumerate(cells):
    x, y = 10 + (i % 4) * (W + 10), 50 + (i // 4) * (H + 5)
    dr.text((x, y), d, fill="black", font=font)
    sheet.paste(im, (x, y + 40))
sheet.save(os.path.join(WD, "combined.png"))
print("ok", sheet.size)
