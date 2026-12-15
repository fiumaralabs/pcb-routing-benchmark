import json
b=json.load(open('tooling/board-geometry.json'))
s=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="26 11 8 13" width="800" height="1300"><rect x="26" y="11" width="8" height="13" fill="white"/>']
for p in b['pads']:
 if p['ref']=='J20' and p['layer']=='F.Cu':
  for poly in p['polygons']:s.append('<polygon points="'+ ' '.join(f'{x},{y}' for x,y in poly)+'" fill="#ddd" stroke="black" stroke-width=".02"/>')
  x,y=p['xy'];s.append(f'<text x="{x-.4}" y="{y}" font-size=".17">{p["number"]}</text>')
for v in b['vias']:
 x,y=v['xy'];s.append(f'<circle cx="{x}" cy="{y}" r=".33" fill="#fbb" opacity=".7"/><circle cx="{x}" cy="{y}" r=".15" fill="#777"/>')
for t in b['traces']:
 if t['layer']!='In3.Cu':continue
 x,y=t['start'];u,v=t['end'];c='blue' if 'GPIO3' in t['net'] else 'green'
 s.append(f'<path d="M {x} {y} L {u} {v}" fill="none" stroke="{c}" stroke-width=".127"/>')
s.append('</svg>');open('logs/routes.svg','w').write(''.join(s))
