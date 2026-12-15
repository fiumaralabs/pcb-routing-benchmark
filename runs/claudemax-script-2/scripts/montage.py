"""combined.png: every copper layer + top assembly view + 3D, labelled."""
from PIL import Image, ImageDraw, ImageFont
import sys
D = '/tmp/rt/lay/'
panels = [('top.png', 'Top: F.Cu + silk + fab'), ('F.Cu.png', 'F.Cu  parts, RF GCPW, GND pour'),
          ('In1.Cu.png', 'In1.Cu  solid GND (RF reference)'), ('In2.Cu.png', 'In2.Cu  signals + GND fill'),
          ('In3.Cu.png', 'In3.Cu  1V8 plane'), ('In4.Cu.png', 'In4.Cu  signals + GND fill'),
          ('B.Cu.png', 'B.Cu  VIN pour, GND lands, signals'), (sys.argv[1], '3D top (DNP parts hidden)')]
PW, PH, HDR = 900, 860, 54
try:
    font = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 30)
    big = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 40)
except Exception:
    font = big = ImageFont.load_default()
cols, rows = 4, 2
out = Image.new('RGB', (cols*PW, rows*(PH + HDR) + 70), (14, 15, 19))
d = ImageDraw.Draw(out)
d.text((20, 14), 'SOM-C1  33 x 31 mm, 6 layers, 78 parts top-side  |  DRC 0 errors / 0 unconnected / parity 0', font=big, fill=(235, 235, 235))
for k, (f, label) in enumerate(panels):
    im = Image.open(f if f.startswith('/') else D + f).convert('RGB')
    im.thumbnail((PW - 20, PH - 10))
    x, y = (k % cols)*PW, 70 + (k//cols)*(PH + HDR)
    d.text((x + 14, y + 10), label, font=font, fill=(220, 220, 140))
    out.paste(im, (x + (PW - im.size[0])//2, y + HDR))
out.save(sys.argv[2])
print(out.size)
