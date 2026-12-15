import os,json,math,sys,collections
from shapely.geometry import LineString,Point,box
from shapely.ops import unary_union
d=json.load(open('scripts/data/layout.json'))
traces=json.load(open('scripts/data/traces.json'))
pads=[p for f in d.values() for p in f['pads']]
def geom(p):
 name,n,x,y,w,h,r,l,t=p
 if t==6:
  from shapely.geometry import Polygon
  sign=1 if name=='L1.1' else -1
  return Polygon([(x+i*sign,y+j*sign) for i,j in [(.75,-.885),(.3,-.4405),(.3,.4405),(.75,.885),(.75,1.85),(.225,1.85),(-.3,1.325),(-.3,-1.325),(.225,-1.85),(.75,-1.85)]])
 if 2*r==min(w,h):
  a,b=w/2-r,h/2-r
  return (Point(x,y) if a==b==0 else LineString([(x-a,y-b),(x+a,y+b)])).buffer(r,quad_segs=32)
 sh=box(x-w/2+r,y-h/2+r,x+w/2-r,y+h/2-r)
 return sh.buffer(r,quad_segs=16) if r else sh
shapes=[(p,geom(p)) for p in pads]
vias=[(n,w,*p[0]) for n,l,w,p in traces if l=='v']
lengths=collections.Counter();lens=collections.Counter()
def inspect():
 print('via type',collections.Counter(n if n in ('VIN','VDD_HOST_1V8','GND') else 'signal' for n,w,x,y in vias))
 print('via to pad gap under 0.2 mm (center to copper edge)')
 for n,w,x,y in vias:
  pad=Point(x,y)
  for p,sh in shapes:
   if abs(p[2]-x)+abs(p[3]-y)>max(p[4],p[5])+2:continue
   m=.05 if p[0].startswith('U3.') else 0
   gap=sh.distance(pad)-m
   if gap<.20-1e-5:print(p[0],n,x,y,'mask gap to drill',round(gap-w/4,4),'mask gap to annulus',round(gap-w/2,4))
 for n,l,w,p in traces:
  if l=='v':continue
  length=LineString(p).length
  lens[l]+=length;lengths[n]+=length
  for s,t in zip(p,p[1:]):
   if math.dist(s,t)<.075:print('short',n,s,t)
 print('mm',sum(lens.values()),lens)
 print('nets',[(n,round(z,3)) for n,z in lengths.most_common(24)])
 print('vias',len(vias))
 print('RF, USB',[(n,round(z,3)) for n,z in lengths.items() if 'RF' in n or 'ANT' in n or 'UFL' in n or 'USB_' in n])
 print('distances')
 for n in sorted(d):
  if not n.startswith('C') or n in ('C40','C41','C42'):continue
  p=d[n]['pads'][0]
  best=min(((math.dist(p[2:4],v[2:4]),v[0]) for v in pads if v[1]==p[1] and v[0].startswith('U')),default=(999,'none'))
  print(n,p[1],best[1],round(best[0],2))
if __name__=='__main__':inspect()
