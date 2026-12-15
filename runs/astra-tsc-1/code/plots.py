"""Render KiCad's six-layer linework at full scale before planes obscure it."""
import os,sys,json,subprocess,re,cairosvg
from pathlib import Path
from convert import Import
src=json.loads(Path('tscircuit.json').read_text())
board=Path('tmp/plot.kicad_pcb')
Import(src).emit(board,poured=0)
subprocess.run(['code/plot',board,'tmp/linework.svg'],check=True)
svg=Path('tmp/linework.svg').read_text()
# Colour key and a narrow dark halo on the KiCad text strokes for legibility.
colours={'#C83434':'#DA5144','#4D7FC4':'#5999E5','#CE7D2C':'#F3AD50','#4FCBCB':'#41D4BA',
         '#DB628B':'#E977CD','#7FC87F':'#C3E276','#F2EDA1':'#FFEAAB','#AFAFAF':'#B6C5D0','#D0D2CD':'#BBCCDA'}
for a,b in colours.items():svg=svg.replace(a,b)
def label(match):
    orig=match[0]
    h='<g style="stroke:#111D2A;stroke-width:0.132;stroke-opacity:0.98">'+orig+'</g>'
    return h+'<g style="stroke:#F2F6FB">'+orig+'</g>'
svg=re.sub('<g class="stroked-text">.*?</g>',label,svg,flags=re.S)
svg=re.sub(r'width="[\d.]+mm" height="[\d.]+mm" viewBox="[^"]+"', 'width="34.5mm" height="32.5mm" viewBox="-0.75 -0.75 34.5 32.5"',svg,count=1)
Path('tmp/plot.svg').write_text(svg)
for path,w in [('combined.png',2760),('tmp/combined-small.png',1062)]:
    cairosvg.svg2png(bytestring=svg.encode(),write_to=path,output_width=w,background_color='#101B28')
