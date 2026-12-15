#!/bin/sh
# usage: combined.sh  -- combined.png: all-layer routing view (pours hidden) + F.Cu with pours + one thumbnail per copper layer
cd "$(dirname "$0")/.."
PY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
mkdir -p tmp/nofill tmp/v && cp out/c1.kicad_pro tmp/nofill/
$PY - 2>logs/nofill.err <<'E'
import pcbnew
b = pcbnew.LoadBoard("out/c1.kicad_pcb")
for z in b.Zones(): z.UnFill()
pcbnew.SaveBoard("tmp/nofill/c1.kicad_pcb", b)
E
SZ=4000 scripts/view.sh tmp/nofill/c1.kicad_pcb tmp/v/c_all.png B.Cu,In4.Cu,In3.Cu,In2.Cu,In1.Cu,F.Cu,F.Fab,Edge.Cuts &
SZ=4000 scripts/view.sh out/c1.kicad_pcb tmp/v/c_F.Cu.png F.Cu,F.Silkscreen,Edge.Cuts &
for l in In1.Cu In2.Cu In3.Cu In4.Cu B.Cu; do SZ=4000 scripts/view.sh out/c1.kicad_pcb tmp/v/c_$l.png $l,Edge.Cuts & done
wait
python3 - <<'E'
from PIL import Image, ImageDraw, ImageFont
W, H, PAD, HD = 1660, 1560, 30, 70
try: font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 34); small = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 26)
except Exception: font = small = ImageFont.load_default()
tw = (2 * W + PAD - 4 * PAD) // 5; th = tw * H // W
out = Image.new("RGB", (2 * W + 3 * PAD, HD + H + HD + th + PAD), "white"); d = ImageDraw.Draw(out)
def put(name, x, y, w, h, label, f):
    im = Image.open(f"tmp/v/c_{name}.png").convert("RGB").crop((0, 0, W, H))
    if (w, h) != (W, H): im = im.resize((w, h), Image.LANCZOS)
    out.paste(im, (x, y)); d.rectangle([x, y, x + w - 1, y + h - 1], outline="black"); d.text((x, y - f.size - 12), label, fill="black", font=f)
put("all", PAD, HD, W, H, "All copper layers, pours hidden: F.Cu red, In2 orange, In4 pink, B.Cu lands blue (+F.Fab)", font)
put("F.Cu", 2 * PAD + W, HD, W, H, "F.Cu with GND pour + VIN pour (coplanar RF: J1 top-left, J10 top-right, J2 right)", font)
labels = {"In1.Cu": "In1: solid GND (RF reference)", "In2.Cu": "In2: signals + GND fill", "In3.Cu": "In3: VDD_HOST_1V8 plane", "In4.Cu": "In4: signals + GND fill", "B.Cu": "B.Cu: GND + J20 lands only"}
for i, (l, t) in enumerate(labels.items()):
    put(l, PAD + i * (tw + PAD), HD + H + HD, tw, th, t, small)
out.save("combined.png"); print(out.size)
out.resize((out.width // 2, out.height // 2), Image.LANCZOS).save("tmp/v/combined_small.png")
E
