import sys,json,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent/'geo-deps'))
from shapely.geometry import Point,LineString,Polygon
from call import call
from frame import frame
b=json.load(open('tooling/board-geometry.json'))
def rf(n):return any(s in n for s in ['RF_MATCH','HOST_RF','BLE_UFL','LTE_ANT','GNSS_ANT'])
for num in ['13','14','25','27','29','41']:
 p=next(p for p in b['pads'] if p['ref']=='U5' and p['number']==num and p['layer']=='F.Cu')
 net=p['net'];a=p['xy'];n=int(num);dx,dy=(-1,0) if n<=12 else ((0,1) if n<=24 else ((1,0) if n<=36 else (0,-1)))
 candidates=[]
 for off in [0,.1,-.1,.2,-.2,.3,-.3]:
  at=(round(a[0]+dx*off,5),round(a[1]+dy*off,5));point=Point(at);blocked=False;rips=[]
  for q in b['pads']:
   if q['net']==net:continue
   clearance=max(.275,.3 if rf(q['net']) else .25)+.005
   if any(point.distance(Polygon(poly))<clearance for poly in q['polygons'] if len(poly)>2):blocked=True;break
  if blocked:continue
  for t in b['traces']:
   if t['net']==net:continue
   clearance=t['width']/2+max(.275,.3 if rf(t['net']) else .25)+.006
   if point.distance(LineString([t['start'],t['end']]))<clearance:
    if rf(t['net']):blocked=True;break
    rips.append((t['uuid'],1+math.dist(t['start'],t['end'])*.05))
  if blocked:continue
  for v in b['vias']:
   if v['net']==net:continue
   clearance=max(v['diameter']/2+.25,v['diameter']/2+.275,v['drill']/2+.35)+.006
   if point.distance(Point(v['xy']))<clearance:rips.append((v['uuid'],3 if v['net']=='GND' else 12))
  candidates.append((sum(c for _,c in rips)+abs(off)*.01,at,rips))
 if not candidates:print('NO PAD VIA',num,flush=True);continue
 cost,at,rips=min(candidates)
 ids={u for u,_ in rips}
 for uuid in ids:assert call('delete_trace',{'traceUuid':uuid}).get('success')
 b['traces']=[t for t in b['traces'] if t['uuid'] not in ids];b['vias']=[t for t in b['vias'] if t['uuid'] not in ids]
 r=call('add_via',{'position':dict(zip(['x','y'],at)),'net':net});assert r.get('success'),r
 b['vias'].append({'uuid':'new-'+num,'net':net,'xy':at,'diameter':.3,'drill':.15})
 call('save_project');print({'pad':num,'at':at,'removed_blockers':len(ids),'cost':cost},flush=True);print(frame('route','clear blocked escape U5.'+num),flush=True)
print(call('refill_zones'))
