#!/bin/zsh
# svg2png.sh in.svg out.png [size] : rasterize via Quick Look, crop to content, add white bg
in=$1; out=$2; s=${3:-6000}; d=$(mktemp -d)
cp "$in" $d/x.svg; (cd $d && qlmanage -t -s $s -o . x.svg >/dev/null 2>&1)
python3 - "$d/x.svg.png" "$out" <<'P'
import sys
from PIL import Image, ImageChops
im = Image.open(sys.argv[1]).convert("RGBA")
bg = Image.new("RGBA", im.size, (255,255,255,255)); bg.alpha_composite(im); im = bg.convert("RGB")
diff = ImageChops.difference(im, Image.new("RGB", im.size, (255,255,255)))
bb = diff.getbbox(); im = im.crop((max(0,bb[0]-10), max(0,bb[1]-10), bb[2]+10, bb[3]+10)); im.save(sys.argv[2])
print(sys.argv[2], im.size)
P
rm -rf $d
