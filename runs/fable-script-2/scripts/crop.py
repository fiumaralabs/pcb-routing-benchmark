# usage: crop.py in.png out.png x0 y0 x1 y1 (board-relative mm) -- crop a view.sh image, upscale
import sys
from PIL import Image
im = Image.open(sys.argv[1]); W = im.size[0]
s = W / 2.4055 / 33.0 if len(sys.argv) < 8 else float(sys.argv[7])
