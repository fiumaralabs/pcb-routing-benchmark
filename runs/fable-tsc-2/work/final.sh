#!/bin/zsh
# usage: final.sh <tag> <t0: seconds from contest start to the start of that tscircuit run>
# Freezes runs/<tag> as the deliverable: out/c1.kicad_pcb, drc.json, frames/, combined.png, top3d.png
set -e
cd ${0:A:h}
./check.sh $1 2>&1 | grep -v "memory leak"
cp runs/$1/drc.json ../drc.json
rm -rf ../frames
python3 frames.py $1 8 $(head -1 ../logs/$1.out | awk '{print $2}') $2
# combined.png: the last frame (all copper layers + silk + outline, pours filled), rasterised and cropped to the board
last=$(ls ../frames/*.svg | tail -1)
qlmanage -t -s 6000 -o scratch_f $last > /dev/null 2>&1
python3 -c "
from PIL import Image, ImageChops
im = Image.open('scratch_f/' + '$last'.split('/')[-1] + '.png').convert('RGB')
box = ImageChops.difference(im, Image.new('RGB', im.size, (255, 255, 255))).getbbox()
im.crop(box).save('../combined.png'); print('combined', im.size, box)"
/opt/homebrew/bin/kicad-cli pcb render --side top --width 1650 --height 1550 --quality high -o ../top3d.png ../out/c1.kicad_pcb > ../logs/render.out 2>&1
ls -la ../combined.png ../top3d.png ../drc.json ../out/c1.kicad_pcb; ls ../frames | wc -l
