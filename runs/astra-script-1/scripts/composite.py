"""Style the native KiCad vector plot and put a fine dark keyline under its reference text."""
import re
from pathlib import Path
src=Path('review/combined.svg').read_text()
def keyline(match):
 block=match.group(0)
 name=match.group(1)
 w=.062
 if name in ['U1','L3','Y1','Y2','C8','C9','C30']: w=.142
 elif name in ['C2','C3','U5','U8','J1','J2','J10','L1','U10']: w=.183
 elif name=='U3': w=.30
 elif name not in tiny: w=.104
 outline=block.replace('<g class="stroked-text">',f'<g stroke="#0E1620" stroke-width="{w}">')
 if name in ['U5','U8','J1','J2','J10','L1','U10']:
  block=block.replace('<g class="stroked-text">','<g stroke="#F1F8FB" stroke-opacity="1" stroke-width="0.092">')
 return outline+block
import json
tiny={r for r,it in json.loads(Path('tmp/final-geometry.json').read_text())['bom'].items() if '0201' in it['footprint']}
def fab(match):
 return re.sub(r'<g class="stroked-text"><desc>([^<>]+)</desc>.*?</g>',keyline,match.group(0),flags=re.DOTALL)
src=re.sub(r'stroke:#AFAFAF;.*?(?=<g style="fill:|$)',fab,src,flags=re.DOTALL)
src=src.replace('stroke:#AFAFAF; stroke-width:0.1000; stroke-opacity:1;','stroke:#ACC3D3; stroke-width:0.0430; stroke-opacity:0.82;')
colors={'AFAFAF':'F1F8FB','4D7FC4':'3774A5','4FCBCB':'44CEC7','DB628B':'AA8EF2','C83434':'DD6747','F2EDA1':'F9DA83','D0D2CD':'95A6B6','FFFFFF':'0E1620'}
for a,b in colors.items(): src=src.replace('#'+a,'#'+b)
src=re.sub(r'width="32.*?viewBox=".*?">','width="35mm" height="33mm" viewBox="-1 -1 35 33">',src,count=1)
src=src.replace('</desc>','''</desc>
<rect x="-1" y="-1" width="35" height="33" fill="#0E1620"/>
<clipPath id="board"><rect x="0" y="0" width="33" height="31"/></clipPath>
<g clip-path="url(#board)"><rect x="0" y="0" width="33" height="31" fill="#172533"/>''',1).replace('</svg>','</g></svg>')
Path('review/combined-dark.svg').write_text(src)
