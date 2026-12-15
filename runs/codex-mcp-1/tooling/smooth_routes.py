import json,sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent/'geo-deps'))
from shapely.geometry import Point,LineString,Polygon
from shapely.ops import unary_union
from call import call
from frame import frame
b=json.load(open('tooling/board-geometry.json'))
for net,layer,padnum in [('/Carrier pads/HOST_SWDIO','In3.Cu','37'),('/Carrier pads/GPIO4','In3.Cu','35'),('/Carrier pads/GPIO3','In4.Cu','36')]:
 ts=[t for t in b['traces'] if t['net']==net and t['layer']==layer]
 start=next(v['xy'] for v in b['vias'] if v['net']==net); path=[start];left=ts[:]
 while left:
  options=[(math.dist(path[-1],t[k]),i,k) for i,t in enumerate(left) for k in ['start','end']]
  dist,i,k=min(options);assert dist<.00001,(net,dist,path[-1]);t=left.pop(i);path.append(t['end' if k=='start' else 'start'])
 width=.127;obs=[]
 for p in b['pads']:
  if p['ref']=='J20' and p['net']!=net:obs += [Polygon(poly).buffer(.1+width/2+.006) for poly in p['polygons'] if len(poly)>2]
 for v in b['vias']:
  if v['net']!=net:obs.append(Point(v['xy']).buffer(max(v['diameter']/2+.1,v['drill']/2+.2)+width/2+.006))
 for t in b['traces']:
  if t['net']!=net and t['layer']==layer:obs.append(LineString([t['start'],t['end']]).buffer(t['width']/2+.1+width/2+.006))
 exact=unary_union(obs)
 def candidates(a,z):
  dx,dy=z[0]-a[0],z[1]-a[1];m=min(abs(dx),abs(dy));sx=1 if dx>=0 else -1;sy=1 if dy>=0 else -1
  return [[a,[a[0]+sx*m,a[1]+sy*m],z],[a,[z[0]-sx*m,z[1]-sy*m],z]]
 smooth=[path[0]];i=0
 while i<len(path)-1:
  chosen=None
  for j in range(len(path)-1,i,-1):
   cs=candidates(path[i],path[j])
   if j==i+1:cs.append([path[i],path[j]])
   valid=[c for c in cs if not exact.intersects(LineString(c))]
   if valid:chosen=min(valid,key=lambda c:LineString(c).length);break
  assert chosen is not None
  for p in chosen[1:]:
   if math.dist(p,smooth[-1])>1e-8:smooth.append(p)
  i=j
 assert not exact.intersects(LineString(smooth))
 print(net,len(ts),'->',len(smooth)-1,'length',LineString(smooth).length,flush=True)
 call('delete_trace',{'net':net,'layer':layer,'includeVias':False})
 b['traces']=[t for t in b['traces'] if not(t['net']==net and t['layer']==layer)]
 for a,z in zip(smooth,smooth[1:]):
  r=call('route_trace',{'start':dict(zip(['x','y'],a)),'end':dict(zip(['x','y'],z)),'net':net,'width':width,'layer':layer});assert r.get('success'),r
  b['traces'].append({'start':a,'end':z,'net':net,'width':width,'layer':layer})
 call('save_project');print(frame('route','simplify '+net),flush=True)
print(call('refill_zones'))
