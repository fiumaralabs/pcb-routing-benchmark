import json,math,numpy as np
from pathlib import Path
parts=json.load(open('tooling/parts.json'))
geos={g['reference']:g for g in json.load(open('tooling/geometry.json'))['geometries']}
fixed={'J20':[16.5,15.5,0],'U3':[12.5,14,0],'J1':[5.9,2.9,0],'U5':[25.5,19.9,0],'U8':[27.8,27.3,90],'U10':[25,4.2,0],'J10':[30,2.7,270],'J2':[29.2,8.7,0],'L4':[31,17.4,90],'L5':[31,15.8,90],'L6':[31,14.2,90],'Y1':[27.8,13.25,90],'Y2':[23.1,13.8,90],'L3':[25.3,14.8,90],'L1':[9.7,24.95,0],'U1':[6,24.3,0],'C2':[3.1,25.15,90],'C3':[6.8,28.5,0],'C9':[13.4,25,0]}
def rot(x,y,a):
 c,s=round(math.cos(math.radians(a))),round(math.sin(math.radians(a)))
 return x*c+y*s,-x*s+y*c

def box(ref,at):
 g=geos[ref];b=g['courtyard_bbox'] or g['pads_bbox'];x0,y0=g['position']['x'],g['position']['y']
 pts=[rot(x-x0,y-y0,at[2]) for x in [b['min_x'],b['max_x']] for y in [b['min_y'],b['max_y']]]
 return [min(p[0] for p in pts)+at[0],min(p[1] for p in pts)+at[1],max(p[0] for p in pts)+at[0],max(p[1] for p in pts)+at[1]]
def pads(ref,at):
 return [(p['net'],np.array(rot(p['x'],p['y'],at[2]))+at[:2],p['n']) for p in parts[ref]['pads'] if p['n']]
def overlap(a,b,gap=0.03):return a[0]<b[2]+gap and a[2]>b[0]-gap and a[1]<b[3]+gap and a[3]>b[1]-gap
forbidden=[]
for p in parts['J20']['pads']:
 if abs(p['x'])>15 or abs(p['y'])>15:
  x,y=p['x']+16.5,p['y']+15.5
  forbidden.append([x-p['w']/2-.5,y-p['h']/2-.5,x+p['w']/2+.5,y+p['h']/2+.5])
for ref,at in fixed.items():
 if ref=='J20':continue
 b=box(ref,at)
 for r,at2 in fixed.items():
  if r!=ref and r!='J20' and ref<r and overlap(b,box(r,at2)):print('FIXED COLLISION',ref,r)
 for f in forbidden:
  if overlap(b,f,0):print('EDGE COLLISION',ref)
# Explicit decoupling targets avoid treating all supply pins as interchangeable.
targets={'C1':('U3','42'),'C4':('U3','42'),'C5':('U3','43'),'C6':('U3','43'),'C7':('U3','42'),'C8':('U1','2'),'C22':('U3','24'),'C30':('U5','10'),'C31':('U5','10'),'C32':('U5','22'),'C33':('U5','36'),'C34':('U5','47'),'C43':('U8','8'),'C80':('U10','B1'),'C81':('U10','J4')}
placement=dict(fixed)
order=['C40','C41','C42','L3','C35','FB2','C37','C36','C39','Y2','C33','C34','C31','C32','C22','C4','C5','C6','C7','C1','C80','C81','C43','C8','C30']
order=[r for r in order if r not in fixed]
order+=sorted(set(parts)-set(fixed)-set(order),key=lambda r:-np.prod(np.array(parts[r]['bbox'])[2:]-np.array(parts[r]['bbox'])[:2]))
xs,ys=np.meshgrid(np.arange(.7,32.4,.15),np.arange(.7,30.4,.15));xy=np.column_stack([xs.ravel(),ys.ravel()])
def choose(ref,placement):
 obstacles=forbidden+[box(r,at) for r,at in placement.items() if r!='J20']
 anchors={}
 for r,at in placement.items():
  for net,p,n in pads(r,at):
   if net and net!='GND' and not net.startswith('unconnected-'):
    anchors.setdefault(net,[]).append((p,r,n))
 best=None
 for angle in [0,90,180,270]:
  b=np.array(box(ref,[0,0,angle]));bs=np.column_stack([xy,xy])+b
  valid=(bs[:,0]>.25)&(bs[:,1]>.25)&(bs[:,2]<32.75)&(bs[:,3]<30.75)
  for ob in obstacles:
   valid &= ~((bs[:,0]<ob[2]+.025)&(bs[:,2]>ob[0]-.025)&(bs[:,1]<ob[3]+.025)&(bs[:,3]>ob[1]-.025))
  candidates=xy[valid]
  if not len(candidates):continue
  score=np.zeros(len(candidates))
  for net,offset,n in pads(ref,[0,0,angle]):
   if net not in anchors:continue
   aa=anchors[net]
   if ref in targets and net in ['VIN','VDD_HOST_1V8','MODEM_IO_1V8']:
    aa=[a for a in aa if (a[1],a[2])==targets[ref]]
   elif net in ['VIN','VDD_HOST_1V8','MODEM_IO_1V8']:
    aa=[a for a in aa if a[1].startswith('U')] or aa
   ap=np.array([a[0] for a in aa])
   dist=np.sqrt(((candidates[:,None,:]+offset-ap[None,:,:])**2).sum(axis=2))
   weight=4 if ref in targets else (2 if ref[0] in 'CLY' else 1)
   score+=weight*dist.min(axis=1)
  # Prefer IC vicinity for ground-only connections, and keep straight placements compact.
  score+=.005*((candidates-np.array([16.5,15.5]))**2).sum(axis=1)
  i=score.argmin()
  if best is None or score[i]<best[0]:best=(score[i],[round(float(v),3) for v in candidates[i]]+[angle])
 if best is None:raise RuntimeError('No room for '+ref)
 return best[1]
for ref in order:
 placement[ref]=choose(ref,placement)
 print(ref,placement[ref],flush=True)
# Revisit the movable parts after every neighbor has a location.
for repeat in range(2):
 for ref in order:
  del placement[ref];placement[ref]=choose(ref,placement)
assert set(placement)==set(parts)
json.dump(placement,open('tooling/placement.json','w'),indent=2)
