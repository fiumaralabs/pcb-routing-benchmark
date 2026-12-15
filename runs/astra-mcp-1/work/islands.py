from routing import *
import re
from shapely.geometry import Polygon
from shapely.ops import unary_union
def zones():
 text=open('out/c1.kicad_pcb').read()
 for z in text.split('\n\t(zone\n')[1:]:
  n=re.search(r'\(net "([^"]+)"',z).group(1)
  for f in z.split('(filled_polygon')[1:]:
   s=f.split('\n\t\t)')[0]
   layer=re.search(r'\(layer "([^"]+)"',s).group(1)
   coords=[tuple(map(float,p)) for p in re.findall(r'\(xy ([-\d.]+) ([-\d.]+)\)',s)]
   if len(coords)>2:yield n,layer,Polygon(coords).buffer(0)
if __name__=='__main__':
 tracks=json.load(open("measured.json"))[1]
 for n,ly,poly in zones():
  pads=[];vs=[]
  for k,(nn,x,y,l,t,h,b,sh,fr,ba,dr,rd) in P.items():
   if n!=nn or not (fr and ly=="F.Cu" or ba and ly=="B.Cu" or dr):continue
   if poly.intersects(rec(l,t,h,b,(min(h-l,b-t)/2 if sh in [0,2] else rd if sh==4 else 0))):pads.append(k)
  for nn,L,x,y,X,Y,w,d in tracks:
   if not d or n!=nn:continue
   if poly.distance(Point(x,y))<.1499:vs.append((x,y))
  print(ly,n,'area',round(poly.area,3),'bounds',*[round(c,3) for c in poly.bounds],'via',len(vs),'pads',len(pads),(' '.join(pads) if len(pads)<40 else ""))
