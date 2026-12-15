from review import *
from shapely.geometry import Polygon
from shapely import affinity
zs=[(n,l,Polygon(p).buffer(0)) for n,l,p in json.load(open('tmp/poly.json'))]
topgnd=unary_union([p for n,l,p in zs if l=='F.Cu' and n=='GND'])
ref=unary_union([p for n,l,p in zs if l=='In1.Cu' and n=='GND'])
for p,g in shapes:
 if p[0] in ['C41.2','C40.2','U5.32','U5.49','C44.2','J1.2','J2.2','J10.2','C42.2','C35.2','C39.2','C31.2','C32.2']:
  print(p[0],'gnd overlap',round(g.intersection(topgnd).area/g.area,4),'gnd gap',round(g.distance(topgnd),5))
for n,l,w,p in traces:
 t=LineString(p) if l==0 else None
 if w==.199:
  print(n,p,'RF/In1',ref.covers(t.buffer(w/2)),round(ref.boundary.distance(t)-w/2,4),'top pour gap',round(t.distance(topgnd)-w/2,4))
 if n=='GND' and l==0:
  for s,a in zip(p,p[1:]):
   print(s,a,'zero overlap length',round(LineString([s,a]).difference(topgnd).length,4),round(LineString([s,a]).length,4))
for n,l,q in zs:
 if n!='GND':continue
 tied=[(x,y) for net,w,x,y in vias if net==n and q.intersects(Point(x,y))]
 print(l,*(round(i,2) for i in q.bounds),round(q.area,2),len(tied),tied if len(tied)<5 else '')
