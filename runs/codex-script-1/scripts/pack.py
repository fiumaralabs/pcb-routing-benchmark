import json,math,numpy as np
parts=json.load(open('packing-input.json'))
fixed=['J20','U3','U5','U8','U10','J1','J10','J2','L4','L5','L6','C40','C41','C42','Y1']
placed={};boxes=[]
def size(r,a):return parts[r]['sizes'][str(a)]
def box(r,x,y,a):
 w,h=size(r,a);return [x-w/2,y-h/2,x+w/2,y+h/2]
def valid(b):
 x,y,X,Y=b
 if x<.25 or y<.25 or X>32.75 or Y>30.75:return False
 for o in boxes+[[0,6.7,1.8,24.3],[31.2,6.7,33,24.3],[7.8,0,25.2,1.8],[5.8,29.2,23.2,31]]:
  if x<o[2]+.025 and X>o[0]-.025 and y<o[3]+.025 and Y>o[1]-.025:return False
 return True
for r in fixed:
 x,y=parts[r]['pos'];a=int(parts[r]['angle'])%360
 if r!='J20':
  b=box(r,x,y,a)
  if not valid(b):print('FIXED INVALID',r,b)
  boxes.append(b)
 placed[r]=[x,y,a]
priority=['R24','R25','R26','R68','R69','R70','R71','R72','R73','C27','C28','C29','R21','R22','R23','C2','C3','L1','U1','C8','C9','C1','C23','C24','C25','C26','L3','Y2','C30','Q1','C22','C4','C5','C6','C7','C35','FB2','C36','C39','C37','C34','C31','C32','C33','C80','C81','R80','R81','R33','C44','C45','R34']
remaining=priority+[r for r in sorted(parts) if r not in fixed+priority]
# Enumerate positions and rotations, preserving the preferred location when space permits.
for r in remaining:
 px,py=parts[r]['pos'];pref=int(parts[r]['angle'])%360
 best=None
 for radius in [1,2,4,8,16,32]:
  candidates=[]
  for a in [pref,(pref+180)%360,(pref+90)%360,(pref+270)%360]:
   w,h=size(r,a)
   xs=np.arange(round(max(.25+w/2,px-radius)*20)/20,min(32.75-w/2,px+radius)+.01,.1)
   ys=np.arange(round(max(.25+h/2,py-radius)*20)/20,min(30.75-h/2,py+radius)+.01,.1)
   xx,yy=np.meshgrid(xs,ys);xx=xx.ravel();yy=yy.ravel()
   ok=np.ones(len(xx),dtype=bool)
   for o in boxes+[[0,6.7,1.8,24.3],[31.2,6.7,33,24.3],[7.8,0,25.2,1.8],[5.8,29.2,23.2,31]]:
    ok &= ~((xx-w/2<o[2]+.025)&(xx+w/2>o[0]-.025)&(yy-h/2<o[3]+.025)&(yy+h/2>o[1]-.025))
   inds=np.where(ok)[0]
   if len(inds):
    costs=(xx[inds]-px)**2+(yy[inds]-py)**2+(0 if a==pref else .2 if (a-pref)%180==0 else .7)
    i=np.argmin(costs);candidates.append((costs[i],xx[inds[i]],yy[inds[i]],a))
  if candidates:best=min(candidates);break
 if best is None:raise RuntimeError('No space '+r)
 cost,x,y,a=best;placed[r]=[round(float(x),3),round(float(y),3),a];boxes.append(box(r,x,y,a))
 print(r,placed[r],f'moved {math.hypot(x-px,y-py):.2f}')
open('placement.json','w').write(json.dumps(placed,indent=2))
