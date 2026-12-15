from common import *
import math
b=p.LoadBoard(str(ROOT/'checkpoints/critical.kicad_pcb'))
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
# Local power fanouts feed a dedicated copper layer. No through vias touch SMT pads.
vinpoly=[(.25,12),(18,12),(18,23.6),(16,23.6),(16,27.5),(11.1,27.5),(11.1,21.3),(6.6,21.3),(6.6,30.75),(.25,30.75)]
vddpoly=[(.25,.25),(32.75,.25),(32.75,30.75),(6.8,30.75),(6.8,21.5),(10.9,21.5),(10.9,27.7),(16.2,27.7),(16.2,23.8),(18.2,23.8),(18.2,11.8),(.25,11.8)]
failed=[]
for ref in sorted(fps):
 for pad in fps[ref].Pads():
  netname=pad.GetNetname()
  if netname not in ['VIN','VDD_HOST_1V8'] or pad.GetAttribute()==p.PAD_ATTRIB_PTH:continue
  if ref=='U1' and pad.GetNumber()=='6':continue
  a=xy(pad.GetPosition());net=pad.GetNetCode();size=.4 if ref in ['U3','C2','C3','C8','C9','L1'] else .3;drill=.2 if size==.4 else .15
  found=None
  for q in candidates(pad):
   if inside(q,vinpoly if netname=='VIN' else vddpoly) and clearvia(q,net,size) and clearseg(a,q,net,.2 if ref in ['U3','C2','C3','C8','C9','L1'] else .127):found=q;break
  if found:
   via(b,net,found,size,drill);track(b,net,[a,found],.2 if ref in ['U3','C2','C3','C8','C9','L1'] else .127)
  else:failed.append((ref,pad.GetNumber(),netname))
 frame(b,'route',f'{ref} supply fanout') if any(x.GetNetname() in ['VIN','VDD_HOST_1V8'] for x in fps[ref].Pads()) else None
print('Power fanout failures',failed)
q=min([xy(t.GetPosition()) for t in b.GetTracks() if isinstance(t,p.PCB_VIA) and t.GetNetname()=='VDD_HOST_1V8'],key=lambda q:math.dist(q,(7.1,22.485)))
track(b,'VDD_HOST_1V8',[(0,22.485),(q[0]-.2,22.485),q],.5,p.In2_Cu)
gnd=b.FindNet('GND').GetNetCode()
# Four capped thermal vias in each exposed paddle; other stitching avoids the SMT pads.
for ref in ['U5','U8']:
 x,y=xy(fps[ref].GetPosition())
 for dx,dy in [(-.55,-.55),(-.55,.55),(.55,-.55),(.55,.55)]:
  via(b,gnd,(x+dx,y+dy));via_points.append((x+dx,y+dy))
for ref in sorted(fps):
 if ref=='J20' or ref in ['J1','J2','J10']:continue
 for pad in fps[ref].Pads():
  if pad.GetNetname()!='GND':continue
  a=xy(pad.GetPosition())
  if any(math.dist(a,q)<1.25 for q in via_points):continue
  for q in candidates(pad):
   if clearvia(q,gnd):via(b,gnd,q);via_points.append(q);break
 frame(b,'route',f'{ref} ground stitching') if ref in ['U3','U5','U8','U10'] else None
# Add a ground via fence beside the RF lines, subject to the same pad and track clearance checks.
rftracks=[t for t in b.GetTracks() if not isinstance(t,p.PCB_VIA) and t.GetNetClassName()=='RF50']
for t in rftracks:
 a,c=xy(t.GetStart()),xy(t.GetEnd());length=math.dist(a,c);dx,dy=(c[0]-a[0])/length,(c[1]-a[1])/length
 for i in range(max(1,math.ceil(length/.9))+1):
  z=i/max(1,math.ceil(length/.9))
  for side in [-1,1]:
   q=(a[0]+z*(c[0]-a[0])-dy*.55*side,a[1]+z*(c[1]-a[1])+dx*.55*side)
   if all(math.dist(q,r)>.65 for r in via_points) and clearvia(q,gnd):via(b,gnd,q);via_points.append(q)
frame(b,'route','RF ground fence')
def zone(net,layer,points,priority=0):
 z=p.ZONE(b);z.SetLayer(layer);z.SetNetCode(b.FindNet(net).GetNetCode());z.SetLocalClearance(p.FromMM(.1));z.SetMinThickness(p.FromMM(.1));z.SetPadConnection(p.ZONE_CONNECTION_FULL);z.SetThermalReliefGap(p.FromMM(.2));z.SetThermalReliefSpokeWidth(p.FromMM(.2));z.SetIslandRemovalMode(p.ISLAND_REMOVAL_MODE_ALWAYS);z.SetMinIslandArea(0);z.SetAssignedPriority(priority)
 o=z.Outline();o.NewOutline()
 for a in points:o.Append(int(p.FromMM(a[0])),int(p.FromMM(a[1])))
 b.Add(z)
full=[(.25,.25),(32.75,.25),(32.75,30.75),(.25,30.75)]
for layer in [p.In1_Cu,p.In4_Cu,p.F_Cu,p.B_Cu]:zone('GND',layer,full)
zone('VDD_HOST_1V8',p.In3_Cu,vddpoly)
zone('VIN',p.In3_Cu,vinpoly)
p.ZONE_FILLER(b).Fill(b.Zones())
frame(b,'pour','Ground reference layers, surface grounds, and split power layer')
save(b,'checkpoints/planes.kicad_pcb')
print('Vias',sum(isinstance(t,p.PCB_VIA) for t in b.GetTracks()))
for z in list(b.Zones()):
 if z.GetLayer() in [p.F_Cu,p.B_Cu]:b.Remove(z)
for t in b.GetTracks():t.SetLocked(True)
print('dsn',p.ExportSpecctraDSN(b,str(ROOT/'checkpoints/route.dsn')))
