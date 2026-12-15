"""Rasterise a kicad-cli SVG via macOS Quick Look (scaled mm size), crop to content, dark background."""
import re, subprocess, sys, tempfile, os, shutil
from PIL import Image, ImageChops
src, dst = sys.argv[1], sys.argv[2]
k = float(sys.argv[3]) if len(sys.argv) > 3 else 2.0
s = open(src).read()
m = re.search(r'width="([\d.]+)mm" height="([\d.]+)mm"', s)
w, h = float(m.group(1)), float(m.group(2))
s = s.replace(m.group(0), f'width="{w*k:.4f}mm" height="{h*k:.4f}mm"', 1)
d = tempfile.mkdtemp()
p = os.path.join(d, 'x.svg')
open(p, 'w').write(s)
subprocess.run(['qlmanage', '-t', '-s', str(int(1700*k)), '-o', d, p], capture_output=True)
im = Image.open(p + '.png').convert('RGB')
bb = ImageChops.difference(im, Image.new('RGB', im.size, (255, 255, 255))).getbbox()
im = im.crop(bb)
# white page background -> dark
px = im.load()
out = Image.new('RGB', im.size, (20, 22, 28))
mask = ImageChops.difference(im, Image.new('RGB', im.size, (255, 255, 255))).convert('L').point(lambda v: 255 if v > 6 else 0)
out.paste(im, (0, 0), mask)
out.save(dst)
shutil.rmtree(d)
print(dst, out.size)
