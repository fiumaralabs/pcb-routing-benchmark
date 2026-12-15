import json,math,random
import numpy as np
from pathlib import Path
D={f['ref']:f for f in json.load(open('geometry.json'))}; B=json.load(open('courtyards.json'))
P={'J20':[16.5,15.5,0],'U3':[13.8,11.8,0],'U5':[27,18.3,270],'U8':[19.5,26.1,90],'U10':[3.9,27.5,0],
'J1':[2.3,3.8,0],'J2':[27.2,29.1,180],'J10':[10,26,270],
'L1':[4,22.8,0],'U1':[8,22.2,180],'C2':[2.8,12,270],'C3':[2.8,17.1,270],
'L4':[27.2,22.9,270],'L5':[27.2,24.45,270],'L6':[27.2,26,270],
'C40':[25.9,23.4,180],'C41':[25.9,24.9,180],'C42':[25.9,26.4,180],
'Y1':[30,25.15,90],'Y2':[29,12.8,0],'L3':[30,22.8,0]}
P.update({'U3':[14,11.8,0],'C2':[2.6,11.6,90],'C3':[2.6,17.6,270],
'C4':[2.7,14.6,0],'C5':[4.3,13,90],'C6':[4.3,15.2,90],'C7':[4.3,17.4,90],
'R74':[4.3,8.2,270],'R75':[4.3,10,270],
'J10':[10.5,26,270],'C8':[10.8,21.3,0],'C9':[7.3,24.7,270],
'C31':[25.4,14.1,0],'C32':[24,13.8,270],
'C33':[28.3,22.75,270],'C35':[31.1,19.9,90],'FB2':[31.1,18.3,90],
'C36':[31.1,16.7,270],'C37':[31.1,15.1,270],'C39':[31.1,21.5,270],
'L3':[30.1,23,0],'Y1':[30,25.2,90],'Y2':[28.3,12.5,0],
'J2':[26.1,29.1,180],'C34':[29.2,27.4,180],'C43':[29.2,28.2,180]})
locked=set(P)
def rot(v,a):
 c=round(math.cos(math.radians(a)));s=round(math.sin(math.radians(a)))
 return np.array([v[0]*c+v[1]*s,-v[0]*s+v[1]*c])
def bb(ref,pos):
 x1,y1,x2,y2=B[ref];a=rot([x1,y1],pos[2]);b=rot([x2,y2],pos[2]);return np.r_[np.minimum(a,b)+pos[:2],np.maximum(a,b)+pos[:2]]
def pads(ref,pos):
 return [(z['n'],z['net'],np.array(pos[:2])+rot([z['dx'],z['dy']],pos[2])) for z in D[ref]['pads'] if z['n']]
edge=[]
for n,net,xy in pads('J20',P['J20']):
 if xy[0] in (0,33):edge.append([xy[0]-1.5,xy[1]-1,xy[0]+1.5,xy[1]+1])
 elif xy[1] in (0,31):edge.append([xy[0]-1,xy[1]-1.5,xy[0]+1,xy[1]+1.5])
explicit={'C1':('U1','2'),'C4':('U3','42'),'C5':('U3','43'),'C6':('U3','42'),'C7':('U3','43'),'C8':('U1','2'),'C9':('U1','6'),'C22':('U3','24'),'C30':('U8','8'),'C31':('U5','10'),'C32':('U5','22'),'C33':('U5','36'),'C34':('U5','48'),'C43':('U5','47'),'C80':('U10','B1'),'C81':('U10','J4')}
grid=np.array([(x,y) for x in np.arange(.6,32.5,.2) for y in np.arange(.6,30.5,.2)])
def candidate(ref):
 obs=np.array(edge+[bb(r,v) for r,v in P.items() if r not in [ref,'J20']]);options=[]
 for angle in [0,90,180,270]:
  off=bb(ref,[0,0,angle]); boxes=np.c_[grid+off[:2],grid+off[2:]]
  valid=(boxes[:,0]>=.1)&(boxes[:,1]>=.1)&(boxes[:,2]<=32.9)&(boxes[:,3]<=30.9)
  for o in obs:
   valid &= (boxes[:,2]+.05<=o[0])|(boxes[:,0]-.05>=o[2])|(boxes[:,3]+.05<=o[1])|(boxes[:,1]-.05>=o[3])
  g=grid[valid]
  if not len(g):continue
  score=np.zeros(len(g))
  rp=pads(ref,[0,0,angle])
  for n,net,offset in rp:
   if net=='GND' or net.startswith('unconnected'):continue
   if ref in explicit and n=='1':
    r,pn=explicit[ref];target=np.array([v for p,nt,v in pads(r,P[r]) if p==pn]);weight=6
   else:
    target=np.array([v for r,pos in P.items() if r!=ref for p,nt,v in pads(r,pos) if nt==net]);weight=1 if net not in ['VIN','VDD_HOST_1V8'] else .5
   if len(target):score+=weight*np.min(np.sum((g[:,None,:]+offset-target[None,:,:])**2,axis=2)**.5,axis=1)
  score += .005*np.linalg.norm(g-[16.5,15.5],axis=1)
  k=int(np.argmin(score));options.append((score[k],[round(float(g[k,0]),3),round(float(g[k,1]),3),angle]))
 if not options:raise RuntimeError('No space '+ref)
 return min(options,key=lambda o:o[0])[1]
remaining=set(D)-locked
order=sorted(remaining,key=lambda r:-(B[r][2]-B[r][0])*(B[r][3]-B[r][1]))
for r in order:P[r]=candidate(r)
random.seed(5)
for i in range(5):
 random.shuffle(order)
 for r in order:P[r]=candidate(r)
json.dump(P,open('placement.json','w'),indent=2)
for r in P:print(r,P[r])
assert set(P)==set(D)
for i,(r,p) in enumerate(P.items()):
 if r=='J20':continue
 a=bb(r,p)
 for s,q in list(P.items())[i+1:]:
  if s=='J20':continue
  b=bb(s,q)
  assert min(a[2],b[2])-max(a[0],b[0])<=0 or min(a[3],b[3])-max(a[1],b[1])<=0,(r,s)
