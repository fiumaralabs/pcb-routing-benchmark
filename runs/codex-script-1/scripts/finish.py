from common import *
import math
b=p.LoadBoard(str(ROOT/'checkpoints/routed.kicad_pcb'))
fps={f.GetReference():f for f in b.GetFootprints()}
allpads=[x for f in b.GetFootprints() for x in f.Pads() if x.IsOnLayer(p.F_Cu)]
keepouts=[]
for f in b.GetFootprints():
 for z in f.Zones():
  if z.GetIsRuleArea() and z.GetDoNotAllowVias():
   c=z.Outline().COutline(0);keepouts.append([xy(c.CPoint(i)) for i in range(c.PointCount())])
def rect(pad):
 box=pad.GetBoundingBox();return tuple(p.ToMM(x) for x in [box.GetLeft(),box.GetTop(),box.GetRight(),box.GetBottom()])
def pdist(q,r):return math.hypot(max(r[0]-q[0],0,q[0]-r[2]),max(r[1]-q[1],0,q[1]-r[3]))
def segdist(q,a,c):
 dx,dy=c[0]-a[0],c[1]-a[1];t=max(0,min(1,((q[0]-a[0])*dx+(q[1]-a[1])*dy)/(dx*dx+dy*dy))) if dx or dy else 0
 return math.hypot(q[0]-a[0]-t*dx,q[1]-a[1]-t*dy)
def inside(q,poly):
 x,y=q;res=False
 for a,c in zip(poly,poly[1:]+poly[:1]):
  if (a[1]>y)!=(c[1]>y) and x<(c[0]-a[0])*(y-a[1])/(c[1]-a[1])+a[0]:res=not res
 return res
def ruleclear(q,r):
 return all(not inside(q,poly) and min(segdist(q,a,c) for a,c in zip(poly,poly[1:]+poly[:1]))>r+.001 for poly in keepouts)
via_points=[]
padrects=[(x,rect(x)) for x in allpads]
def clearvia(q,net,size=.3,allow_pad=False):
 r=size/2
 if not(.4<q[0]<32.6 and .4<q[1]<30.6) or not ruleclear(q,r):return False
 for pad,box in padrects:
  gap=.035 if pad.GetNetCode()==net else .151 if 'RF' in pad.GetNetClassName() else .131
  if pad.GetNetCode()==net and allow_pad:continue
  if pdist(q,box)<r+gap:return False
 for t in b.GetTracks():
  if isinstance(t,p.PCB_VIA):
   if math.dist(q,xy(t.GetPosition()))<max(.351,(size+p.ToMM(t.GetWidth(p.F_Cu) if isinstance(t,p.PCB_VIA) else t.GetWidth()))/2+(.131 if t.GetNetCode()!=net else .01)):return False
  elif t.GetNetCode()!=net:
   gap=.151 if 'RF' in t.GetNetClassName() else .131
   if segdist(q,xy(t.GetStart()),xy(t.GetEnd()))<r+p.ToMM(t.GetWidth(p.F_Cu) if isinstance(t,p.PCB_VIA) else t.GetWidth())/2+gap:return False
 return True
def clearseg(a,c,net,w=.127):
 n=max(1,int(math.dist(a,c)/.025))
 for i in range(n+1):
  q=(a[0]+(c[0]-a[0])*i/n,a[1]+(c[1]-a[1])*i/n)
  if not ruleclear(q,w/2):return False
  for pad,box in padrects:
   if pad.GetNetCode()!=net and pdist(q,box)<w/2+(.151 if 'RF' in pad.GetNetClassName() else .101):return False
  for t in b.GetTracks():
   if t.GetNetCode()==net:continue
   if isinstance(t,p.PCB_VIA):
    if math.dist(q,xy(t.GetPosition()))<w/2+p.ToMM(t.GetWidth(p.F_Cu) if isinstance(t,p.PCB_VIA) else t.GetWidth())/2+.101:return False
   elif t.GetLayer()==p.F_Cu:
    if segdist(q,xy(t.GetStart()),xy(t.GetEnd()))<w/2+p.ToMM(t.GetWidth(p.F_Cu) if isinstance(t,p.PCB_VIA) else t.GetWidth())/2+(.151 if 'RF' in t.GetNetClassName() else .101):return False
 return True
def candidates(pad):
 a=xy(pad.GetPosition());box=rect(pad)
 result=[]
 for d in [.22,.32,.45,.6,.8,1.0,1.3,1.6]:
  for i in range(16):
   angle=i*math.pi/8;dx,dy=math.cos(angle),math.sin(angle)
   radial=max((box[2]-box[0])/2*abs(dx),(box[3]-box[1])/2*abs(dy))+d
   result.append((a[0]+radial*dx,a[1]+radial*dy))
 return sorted(result,key=lambda q:math.dist(q,a))
# Keep RF corners at 45 degrees and remove the carrier-land reference from the assembly view.
fps['J20'].Reference().SetVisible(False)
for t in b.GetTracks():
 if isinstance(t,p.PCB_VIA) or t.GetNetname()!='/Host and flash/RF_MATCH2':continue
 for get,setter in [(t.GetStart,t.SetStart),(t.GetEnd,t.SetEnd)]:
  q=xy(get())
  if math.dist(q,(25.0,11.8))<.001:setter(v(24.94,11.8))
  elif math.dist(q,(25.48,12.0))<.001:setter(v(25.46,12.0))
gnd=b.FindNet('GND').GetNetCode()
via_points=[xy(t.GetPosition()) for t in b.GetTracks() if isinstance(t,p.PCB_VIA) and t.GetNetname()=='GND']
# Add a ground via fence beside the RF lines, subject to the same pad and track clearance checks.
rftracks=[t for t in b.GetTracks() if not isinstance(t,p.PCB_VIA) and 'RF50' in t.GetNetClassName()]
for t in rftracks:
 a,c=xy(t.GetStart()),xy(t.GetEnd());length=math.dist(a,c);dx,dy=(c[0]-a[0])/length,(c[1]-a[1])/length
 for i in range(max(1,math.ceil(length/.9))+1):
  z=i/max(1,math.ceil(length/.9))
  for side in [-1,1]:
   q=(a[0]+z*(c[0]-a[0])-dy*.55*side,a[1]+z*(c[1]-a[1])+dx*.55*side)
   if all(math.dist(q,r)>.65 for r in via_points) and clearvia(q,gnd):via(b,gnd,q);via_points.append(q)


for text,x,y in [('SOM-C1',3.5,.5),('LTE',3.35,25.9),('BLE',22.9,6.2),('GNSS',29.5,12.0)]:
 t=p.PCB_TEXT(b);t.SetText(text);t.SetPosition(v(x,y));t.SetLayer(p.F_SilkS);t.SetTextSize(v(.55,.55));t.SetTextThickness(p.FromMM(.08));b.Add(t)
p.ZONE_FILLER(b).Fill(b.Zones())
frame(b,'pour','Final RF fence and markings')
save(b,'checkpoints/finished.kicad_pcb')
