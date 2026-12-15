import sys,json,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent/'geo-deps'))
from shapely.geometry import Point,LineString,Polygon
from shapely.ops import unary_union
from call import call
from frame import frame
b=json.load(open('tooling/board-geometry.json'))
drc=json.load(open(sys.argv[1]))
need=set()
for v in drc['unconnected_items']:
 for item in v['items']:
  desc=item['description']
  if ' of U5 on F.Cu' in desc:need.add(desc.split(' ')[1])
for num in sorted(need,key=int):
 if num in ['7','11','25','46']:continue
 p=next(p for p in b['pads'] if p['ref']=='U5' and p['number']==num and p['layer']=='F.Cu')
 net=p['net'];a=p['xy'];width=.1
 def rf(n):return any(s in n for s in ['RF_MATCH','HOST_RF','BLE_UFL','LTE_ANT','GNSS_ANT'])
 obsF=[];obsVia=[]
 for q in b['pads']:
  shapes=[Polygon(poly) for poly in q['polygons'] if len(poly)>2]
  if q['net']!=net:
   clear=.15 if rf(q['net']) else .1
   obsVia += [s.buffer(.15+clear+.005) for s in shapes]
   if q['layer']=='F.Cu':obsF += [s.buffer(width/2+clear+.005) for s in shapes]
  elif not (q['ref']=='U5' and q['number']==num):obsVia += [s.buffer(.16) for s in shapes]
 for t in b['traces']:
  if t['net']==net:continue
  line=LineString([t['start'],t['end']]);clear=.15 if rf(t['net']) else .1
  obsVia.append(line.buffer(t['width']/2+.15+clear+.005))
  if t['layer']=='F.Cu':obsF.append(line.buffer(t['width']/2+width/2+clear+.005))
 for v in b['vias']:
  if v['net']==net:continue
  pt=Point(v['xy']);clear=.15 if rf(v['net']) else .1
  obsVia.append(pt.buffer(v['diameter']/2+.15+clear+.005));obsF.append(pt.buffer(v['diameter']/2+width/2+clear+.005))
 f=unary_union(obsF);via=unary_union(obsVia)
 n=int(num)
 dx,dy=(-1,0) if n<=12 else ((0,1) if n<=24 else ((1,0) if n<=36 else (0,-1)))
 candidates=[]
 for d in [0,.1,.2,.3,.4,.5,.6,.7,.8,1,1.2]:
  for offset in [0,.05,-.05,.1,-.1]:
   at=(round(a[0]+dx*d+dy*offset,5),round(a[1]+dy*d-dx*offset,5))
   if via.intersects(Point(at)):continue
   bend=(a[0]+dx*max(0,d-abs(offset)),a[1]+dy*max(0,d-abs(offset)))
   path=[a,bend,at]
   line=LineString(path)
   if f.intersects(line):continue
   candidates.append((line.length,path,at))
 if not candidates:
  print('No clear escape',num,net,flush=True);continue
 _,path,at=min(candidates)
 for start,end in zip(path,path[1:]):
  if start==end:continue
  r=call('route_trace',{'start':dict(zip(['x','y'],start)),'end':dict(zip(['x','y'],end)),'net':net,'width':width,'layer':'F.Cu'});assert r.get('success'),r
  b['traces'].append({'net':net,'start':start,'end':end,'layer':'F.Cu','width':width})
 r=call('add_via',{'position':dict(zip(['x','y'],at)),'net':net});assert r.get('success'),r
 b['vias'].append({'net':net,'xy':at,'diameter':.3,'drill':.15})
 call('save_project');print(frame('route','host escape U5.'+num),flush=True)
