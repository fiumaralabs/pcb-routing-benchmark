import os,json,statistics,collections,xml.etree.ElementTree as ET,math,pathlib,hashlib
from layout import *
from pathlib import Path
assert Path('out/c1.kicad_pro').read_bytes()==Path('hardware/c1/c1.kicad_pro').read_bytes()
for p in Path('hardware/c1').glob('*.kicad_sch'):assert p.read_bytes()==(Path('out')/p.name).read_bytes()
d=json.load(open('logs/current.json'));assert set(d)==set(raw)==set(P)
for r in d:
 f=d[r];u=raw[r]
 for field in ('pads','footprint','side'):
  assert f[field]==u[field],(r,field)
 for field in ('cr','fab'):
  assert len(f[field])==len(u[field])
  assert all(math.isclose(a,b,abs_tol=0.000011) for a,b in zip(f[field],u[field])),(r,field)
 x,y,rot=f['at']
 assert math.dist((x-100,y-90),P[r][:2])<1e-5 and (rot-P[r][2])%360==0,r
print('input pads, side, local geometry, positions and angles checked')
for j in range(4):
 e=[pads[f'J20.{i}'] for i in range(14*j+1,14*j+15)]
 assert all(abs(math.dist(a[:2],b[:2])-1.27)<1e-6 for a,b in zip(e,e[1:]))
 assert all(p[j%2]==[0,31,33,0][j] and p[5]==.65 for p in e)
 print(j,e[0][:2],e[-1][:2])
log=[json.loads(line) for line in open('frames/log.jsonl')]
assert len(log)==len(list(Path('frames').glob('*.svg')))
assert all(a['t']<=b['t'] for a,b in zip(log,log[1:]))
assert all(r['frame']==i and r['phase'] in ['place','route','pour'] and 'step' in r and 'placed' in r and 'vias' in r and 'unrouted' in r for i,r in enumerate(log,1))
for i in range(1,len(log)+1):
 f=Path('frames')/('%04d.svg'%i)
 assert ET.parse(str(f)).getroot().tag.endswith('svg')
print(len(log),collections.Counter(r['phase'] for r in log),log[-1])
print('all SVGs parsed')
for f in ['drc.json','inspect/refill-drc.json']:
 rpt=json.load(open(f));print(f,rpt['included_severities'],len(rpt['violations']),len(rpt['unconnected_items']),len(rpt['schematic_parity']))
 assert not any(rpt[k] for k in ('violations','unconnected_items','schematic_parity'))
print('PCB SHA-256',hashlib.sha256(Path('out/c1.kicad_pcb').read_bytes()).hexdigest())
