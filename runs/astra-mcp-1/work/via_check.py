from islands import *
from shapely.ops import nearest_points
from shapely import contains_xy
from shapely.geometry import LineString
actions.update(json.load(open('tmp/actions.json')))
def keep(layerskip=[],margin=.21):
 obs=[]
 for k,(n,x,y,l,t,h,b,sh,fr,ba,dr,rd) in P.items():
  g=rec(l,t,h,b,(min(h-l,b-t)/2 if sh in [0,2] else rd if sh==4 else 0))
  gap=margin if n=='GND' else .28 if short(n) not in RF else .35
  obs.append(g.buffer(gap,quad_segs=12))
 for a in actions.values():
  for n,L,x,y,X,Y,w,h in a:
   if L in layerskip and not h:continue
   if h:obs.append(Point(x,y).buffer(.43))
   elif n!='GND':obs.append(LineString([(x,y),(X,Y)]).buffer(w/2+(.42 if short(n) in RF else .28)))
 for l,t,h,b in [(2.94,1.30,6.94,4.45),(26.12,1.25,30.12,4.40),(8.2,25.15,11.35,29.15)]:
  obs.append(box(l,t,h,b).buffer(.16))
 return unary_union(obs)
def show(skip=[]):
 obs=keep(skip,.193)
 for n,L,p in zones():
  if L=='F.Cu' and n=='GND' and p.area<10:
   a=p.difference(obs)
   if not a.area:print(p.bounds,'no candidates');continue
   print(p.bounds,'->',[(tuple(map(lambda z:round(z,3),piece.bounds)),round(piece.area,3)) for piece in getattr(a,'geoms',[a]) if piece.area>0.0001])
if __name__=='__main__':show();show(['In3.Cu'])
