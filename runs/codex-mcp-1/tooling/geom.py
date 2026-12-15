import sys,json,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/'geo-deps'))
from shapely.geometry import Point,LineString,box,Polygon
parts=json.load(open('tooling/parts.json'));plan=json.load(open('tooling/placement.json'))
def transform(ref,x,y):
 a,b,ang=plan[ref];c=round(math.cos(math.radians(ang)));s=round(math.sin(math.radians(ang)))
 return (round(a+c*x+s*y,6),round(b-s*x+c*y,6))
pads=[]
for ref,part in parts.items():
 for p in part['pads']:
  if not p['n']:continue
  # The J20 central lands exist only on B.Cu.
  bottom=ref=='J20' and abs(p['x'])<10 and abs(p['y'])<3
  xy=transform(ref,p['x'],p['y']); w,h=p['w'],p['h']
  if plan[ref][2]%180:w,h=h,w
  pads.append({'ref':ref,'num':p['n'],'net':p['net'],'xy':xy,'shape':box(xy[0]-w/2,xy[1]-h/2,xy[0]+w/2,xy[1]+h/2),'bottom':bottom,'w':w,'h':h})
keepouts=[Polygon([transform(r,x,y) for x,y in [(-2,-1.1),(2,-1.1),(2,2.05),(.5,2.05),(.5,1),(-.5,1),(-.5,2.05),(-2,2.05)]]) for r in ['J1','J2','J10']]
traces=[]
for t in json.load(open('tooling/traces.json'))['traces']:
 if t['layer']=='F.Cu':traces.append((t['net'],LineString([(t['start']['x'],t['start']['y']),(t['end']['x'],t['end']['y'])]),t['width']))
def rf(net):return any(k in net for k in ['LTE_ANT','GNSS_ANT','HOST_RF','RF_MATCH','BLE_UFL'])
def safe_route(net,points,width):
 line=LineString(points)
 if any(line.distance(k)<width/2+.001 for k in keepouts):return False
 for p in pads:
  if p['bottom'] or p['net']==net:continue
  if line.distance(p['shape'])<width/2+(.15 if rf(net) or rf(p['net']) else .1)+.005:return False
 for n,t,w in traces:
  if n!=net and line.distance(t)<(width+w)/2+(.15 if rf(net) or rf(n) else .1)+.005:return False
 return True

def routes(a,b):
 dx=b[0]-a[0];dy=b[1]-a[1];m=min(abs(dx),abs(dy));sx=1 if dx>=0 else -1;sy=1 if dy>=0 else -1
 for points in [[a,(a[0]+sx*m,a[1]+sy*m),b],[a,(b[0]-sx*m,b[1]-sy*m),b],[a,(a[0],b[1]),b],[a,(b[0],a[1]),b]]:
  result=[]
  for p in points:
   if not result or p!=result[-1]:result.append(p)
  if len(result)>1:yield result
