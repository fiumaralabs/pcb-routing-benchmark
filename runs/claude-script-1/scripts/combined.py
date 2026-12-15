"""combined.png: 3x2 tile of per-layer renders with labels."""
import subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont
import cairosvg
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pcb = sys.argv[1]
tiles = [('F.Cu + silk', 'F.Cu,F.Silkscreen,Edge.Cuts'), ('In1.Cu (GND)', 'In1.Cu,Edge.Cuts'), ('In2.Cu', 'In2.Cu,Edge.Cuts'),
         ('In3.Cu', 'In3.Cu,Edge.Cuts'), ('In4.Cu (VIN | 1V8)', 'In4.Cu,Edge.Cuts'), ('B.Cu (GND)', 'B.Cu,Edge.Cuts')]
ims = []
for i, (name, layers) in enumerate(tiles):
    svg, png = f'/tmp/t{i}.svg', f'/tmp/t{i}.png'
    subprocess.run(['kicad-cli', 'pcb', 'export', 'svg', '--layers', layers, '--mode-single', '--fit-page-to-board',
                    '--exclude-drawing-sheet', '-o', svg, pcb], capture_output=True)
    cairosvg.svg2png(url=svg, write_to=png, output_width=1100, background_color='black')
    im = Image.open(png).convert('RGB'); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 330, 44], fill='black'); d.text((8, 6), name, fill='white', font=ImageFont.load_default(28))
    ims.append(im)
w, h = ims[0].size
out = Image.new('RGB', (3 * w + 20, 2 * h + 10), 'gray')
for i, im in enumerate(ims):
    out.paste(im, ((i % 3) * (w + 10), (i // 3) * (h + 10)))
out.save(W + '/combined.png')
