from layout import *
from math import hypot
route=[];steps=[];vias={}; VIA=.3
F='F.Cu';B='B.Cu';I='In3.Cu';PWR='In2.Cu'; G='GND';V='VDD_HOST_1V8';VIN='VIN'
rf={'HOST_RF','RF_MATCH1','RF_MATCH2','BLE_UFL','LTE_ANT','GNSS_ANT'}
def step(desc):
 steps.append([desc,[]])
def pt(a):
 if type(a)==str:
  if a in vias:return vias[a][0]
  x,y,w,h,n,d,_=pads[a]
  if d:return (.58 if x==0 else 32.42 if x==33 else x,.58 if y==0 else 30.42 if y==31 else y)
  return (x,y)
 return tuple(a)
def netname(a):
 return vias[a][1] if a in vias else pads[a][4]
def add(n,w,l,a,b=None):
 line=[n,w,l,*a,*(b or [])]
 route.append(line)
 steps[-1][1].append([nets[n],*line[1:]])
def via(n,x,y,label=None):
 a=(x,y)
 if label:
  assert label not in vias,label
  vias[label]=a,n
 add(n,VIA,'v',a)
 return a
def gnd(*args):
 for x,y in args:via(G,x,y)
def wire(*points,n=None,w=.127,l=F):
 for a in points:
  if type(a)==str and a not in ['d','s']:
   if n:assert n==netname(a),(n,a,netname(a))
   else:n=netname(a)
 assert n,points
 mode=None;a=pt(points[0])
 for p in points[1:]:
  if p in ['d','s']:
   mode=p
   continue
  b=pt(p);x,y=a;dx,dy=round(b[0]-x,6),round(b[1]-y,6)
  if min(abs(dx),abs(dy),abs(abs(dx)-abs(dy)))>0.00001:
   assert mode, (n,a,b,steps[-1][0])
   h=min(abs(dx),abs(dy));i=h if dx>=0 else -h;j=h if dy>=0 else -h
   c=(round(x+i,6),round(y+j,6)) if mode=='d' else (round(b[0]-i,6),round(b[1]-j,6))
   add(n,w,l,a,c);a=c
  if a!=b:add(n,w,l,a,b)
  a=b;mode=None
def join(n,*points,w=.127,l=F):wire(*points,n=n,w=w,l=l)
def check():
 from validation import validate
 validate(pads,route,rf)
 json.dump(steps,open('logs/steps.json','w'))
 print('Steps',len(steps),'vias',sum(t[2]=='v' for t in route),'segments',sum(t[2]!='v' for t in route),'length',round(sum(hypot(t[3]-t[5],t[4]-t[6]) for t in route if t[2]!='v'),2))
