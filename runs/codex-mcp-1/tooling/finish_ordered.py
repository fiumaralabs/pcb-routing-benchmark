import sys,json,math,heapq,numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent/'geo-deps'))
from shapely.geometry import Point,LineString,Polygon
from shapely.ops import unary_union
from shapely import contains_xy
from call import call
from frame import frame
b=json.load(open('tooling/board-geometry.json'))
step=.05;nx=661;ny=621
xx,yy=np.meshgrid(np.arange(nx)*step,np.arange(ny)*step)
for net,padnum in [('/Carrier pads/GPIO4','35'),('/Carrier pads/GPIO3','36')]:
 start=next(v['xy'] for v in b['vias'] if v['net']==net)
 prefix=[start]
 if net.endswith('GPIO4'): prefix += [[27.3,23.05],[29.0,23.05]];start=prefix[-1]
 target=next(p['xy'] for p in b['pads'] if p['ref']=='J20' and p['number']==padnum);target=[32.5,target[1]]
 width=.127;obs=[]
 for p in b['pads']:
  if p['ref']!='J20' or p['net']==net or not (p['xy'][0] in [0,33] or p['xy'][1] in [0,31]):continue
  obs += [Polygon(poly).buffer(.1+width/2+.006) for poly in p['polygons'] if len(poly)>2]
 for v in b['vias']:
  if v['net']==net:continue
  obs.append(Point(v['xy']).buffer(max(v['diameter']/2+.1,v['drill']/2+.2)+width/2+.006))
 for t in b['traces']:
  if t['net']==net or t['layer']!='In3.Cu':continue
  obs.append(LineString([t['start'],t['end']]).buffer(t['width']/2+.1+width/2+.006))
 exact=unary_union(obs);expanded=exact.buffer(.035)
 free=~contains_xy(expanded,xx,yy)
 free &= (xx>.32)&(xx<32.68)&(yy>.32)&(yy<30.68)
 def index(p):return int(round(p[1]/step))*nx+int(round(p[0]/step))
 def point(i):return (i%nx*step,i//nx*step)
 def nearby(p):
  ix,iy=round(p[0]/step),round(p[1]/step)
  return [int(y*nx+x) for x in range(ix-3,ix+4) for y in range(iy-3,iy+4) if 0<=x<nx and 0<=y<ny and free[y,x] and not exact.intersects(LineString([p,point(int(y*nx+x))]))]
 starts=nearby(start);ends=set(nearby(target));assert starts and ends,(net,'no grid entry',starts,ends)
 goals=[point(i) for i in ends];tx,ty=target
 g=np.full(nx*ny,np.inf);parent=np.full(nx*ny,-1,dtype=np.int32);heap=[]
 for i in starts:
  g[i]=math.dist(start,point(i));heapq.heappush(heap,(g[i]+math.dist(point(i),target),i))
 closed=set();found=None
 dirs=[(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]
 while heap:
  _,i=heapq.heappop(heap)
  if i in closed:continue
  closed.add(i)
  if i in ends:found=i;break
  x,y=i%nx,i//nx
  for dx,dy in dirs:
   x2,y2=x+dx,y+dy
   if not (0<=x2<nx and 0<=y2<ny and free[y2,x2]):continue
   j=y2*nx+x2;cost=g[i]+step*(math.sqrt(2) if dx and dy else 1)
   if cost<g[j]-1e-10:
    g[j]=cost;parent[j]=i;heapq.heappush(heap,(cost+math.hypot(x2*step-tx,y2*step-ty),j))
 assert found is not None,(net,'no path',len(closed))
 path=[];i=found
 while i>=0:path.append(point(i));i=int(parent[i])
 path=prefix+list(reversed(path))+[target]
 clean=[path[0]]
 for i in range(1,len(path)-1):
  a,c,e=clean[-1],path[i],path[i+1]
  if abs((c[0]-a[0])*(e[1]-c[1])-(c[1]-a[1])*(e[0]-c[0]))>1e-8:clean.append(c)
 clean.append(path[-1])
 assert not exact.intersects(LineString(clean)),(net,'path clearance')
 # Cut grid stair-steps when a clear horizontal, vertical or 45-degree shortcut exists.
 smooth=[clean[0]];i=0
 while i<len(clean)-1:
  chosen=i+1
  for j in range(len(clean)-1,i,-1):
   dx,dy=clean[j][0]-clean[i][0],clean[j][1]-clean[i][1]
   if min(abs(dx),abs(dy),abs(abs(dx)-abs(dy)))<1e-7 and not exact.intersects(LineString([clean[i],clean[j]])):
    chosen=j;break
  smooth.append(clean[chosen]);i=chosen
 assert not exact.intersects(LineString(smooth))
 print(net,'segments',len(smooth)-1,'length',LineString(smooth).length,'visited',len(closed),flush=True)
 for a,e in zip(smooth,smooth[1:]):
  if math.dist(a,e)<1e-8:continue
  r=call('route_trace',{'start':dict(zip(['x','y'],a)),'end':dict(zip(['x','y'],e)),'net':net,'width':width,'layer':'In3.Cu'});assert r.get('success'),r
  b['traces'].append({'start':a,'end':e,'net':net,'width':width,'layer':'In3.Cu'})
 call('save_project');print(frame('route','complete '+net),flush=True)
print(call('refill_zones'))
