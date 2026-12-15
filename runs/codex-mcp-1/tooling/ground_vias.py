from geom import *
from call import call
from frame import frame
existing=[]
def safe_via(xy,allow_pad=False):
 p=Point(xy)
 if not (.45<xy[0]<32.55 and .45<xy[1]<30.55):return False
 if any(p.distance(k)<.17 for k in keepouts):return False
 for pad in pads:
  d=p.distance(pad['shape'])
  if pad['net']!='GND' and d<.265:return False
  if pad['net']=='GND' and not allow_pad and d<.18:return False
 if any(p.distance(t)<.15+w/2+(.15 if rf(n) else .1)+.01 for n,t,w in traces if n!='GND'):return False
 if any(math.dist(xy,v)<.45 for v in existing):return False
 return True

def add(xy,allow_pad=False):
 xy=[round(v,4) for v in xy]
 if not safe_via(xy,allow_pad):return False
 r=call('add_via',{'position':dict(zip(['x','y'],xy)),'net':'GND'});assert r.get('success'),r
 existing.append(xy)
 if len(existing)%6==0:
  call('save_project');print(frame('route','ground stitching '+str(len(existing))),flush=True)
 return True
# Thermal-pad vias are intentionally in-pad; their fabrication requirement is recorded.
for ref,points in [('U5',[(-.8,-.8),(.8,-.8),(-.8,.8),(.8,.8)]),('U8',[(-.6,-.6),(.6,.6)])]:
 for x,y in points:add(transform(ref,x,y),True)
# RF fences come first so other ground stitches cannot displace them.
for net,line,width in list(traces):
 if not rf(net):continue
 a,b=list(line.coords)[0],list(line.coords)[-1];dx,dy=b[0]-a[0],b[1]-a[1];length=math.hypot(dx,dy)
 if length<.3:continue
 for side in [-1,1]:
  for i in range(math.ceil(length/.8)+1):
   t=i/math.ceil(length/.8);add((a[0]+t*dx-side*dy/length*.65,a[1]+t*dy+side*dx/length*.65))
for p in sorted([p for p in pads if p['net']=='GND' and not p['bottom']],key=lambda p:(p['ref'] not in ['U3','U10'],p['ref'])):
 if any(math.dist(p['xy'],v)<1.2 for v in existing):continue
 options=[]
 for radius in [.4,.5,.6,.7,.8,.9,1.0,1.2]:
  for ang in range(0,360,30):
   xy=(p['xy'][0]+radius*math.cos(math.radians(ang)),p['xy'][1]+radius*math.sin(math.radians(ang)))
   if safe_via(xy):options.append((radius,xy))
  if options:break
 if options:add(options[0][1])
call('save_project');print(frame('route','ground stitching complete'),flush=True)
json.dump({'ground_vias':existing,'intentional_thermal_vias_in_pad':6},open('tooling/ground-vias.json','w'),indent=2)
