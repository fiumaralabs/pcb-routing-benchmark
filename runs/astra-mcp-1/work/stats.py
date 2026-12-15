from islands import *
from math import hypot,dist
import statistics
zones_list=list(zones())
meas,tracks=json.load(open('measured.json'))
rfmeas={}
for n in sorted(RF):
 tt=[(LineString([(x,y),(X,Y)]),layer,w) for nn,layer,x,y,X,Y,w,h in tracks if short(nn)==n]
 geom=unary_union([g.buffer(w/2) for g,_,w in tt])
 ref=unary_union([s for net,layer,s in zones_list if net=='GND' and layer=='In1.Cu'])
 gd=unary_union([s for net,layer,s in zones_list if net=='GND' and layer=='F.Cu'])
 rfmeas[n]=dict(length=round(sum(g.length for g,_,_ in tt),5),widths=sorted(set(w for _,_,w in tt)),layers=sorted(set(l for _,l,_ in tt)),min_gap=round(gd.distance(geom),6),under=ref.covers(geom),ref_margin=round(ref.boundary.distance(geom),4))
 print(n,rfmeas[n])
print('All ground vias',sum(n=='GND' and h>0 for n,_,x,y,X,Y,w,h in tracks))
closest=[]
for n,layer,x,y,X,Y,w,h in tracks:
 if not h:continue
 for k,(nn,a,b,l,t,r,z,sh,fr,ba,dr,rd) in P.items():
  if dr:continue
  pad=rec(l,t,r,z,min(r-l,z-t)/2 if sh in [0,2] else rd if sh==4 else 0)
  gap=pad.distance(Point(x,y))
  closest.append((round(gap-h/2,5),round(gap-w/2,5),k,x,y,n))
print('via clearances to pads',sorted(closest)[:14])
caps={}
for k,(n,x,y,*_) in sorted(P.items()):
 if not k.startswith('C') or not k.endswith('.1'):continue
 ic=[(round(hypot(X-x,Y-y),4),p) for p,(nn,X,Y,*_) in P.items() if nn==n and p.startswith('U')]
 if not ic:continue
 caps[k.split('.')[0]]=min(ic)
print(caps,'median',statistics.median(c[0] for c in caps.values()))
print('Zone count',len(zones_list),'polygons')
