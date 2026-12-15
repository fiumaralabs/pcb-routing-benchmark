import pcbnew as p,json,math,sys
b=p.LoadBoard(sys.argv[1]);mm=p.ToMM
tracks=[];vias=[];pads=[];fp={f.GetReference():f for f in b.GetFootprints()}
for t in b.GetTracks():
 if isinstance(t,p.PCB_VIA):vias.append((mm(t.GetPosition().x),mm(t.GetPosition().y),mm(t.GetWidth())/2,mm(t.GetDrillValue())/2,t.GetNetname()))
 elif t.GetNetname()!='GND':tracks.append((mm(t.GetStart().x),mm(t.GetStart().y),mm(t.GetEnd().x),mm(t.GetEnd().y),mm(t.GetWidth())/2,t.GetNetname(),t.GetLayer()))
for f in b.GetFootprints():
 for z in f.Pads():
  if z.GetNetname()=='GND' or not z.GetNumber():continue
  q=z.GetBoundingBox();pads.append(([mm(q.GetX()),mm(q.GetY()),mm(q.GetRight()),mm(q.GetBottom())],z.GetNetname(),z.IsOnLayer(p.F_Cu)))
def ds(x,y,a,c):
 dx=c[0]-a[0];dy=c[1]-a[1];t=max(0,min(1,((x-a[0])*dx+(y-a[1])*dy)/(dx*dx+dy*dy))) if dx or dy else 0
 return math.hypot(x-a[0]-t*dx,y-a[1]-t*dy)
def dr(x,y,q):return math.hypot(max(q[0]-x,0,x-q[2]),max(q[1]-y,0,y-q[3]))
def clearance(n):return .15 if n in ['/Modem and SIM/LTE_ANT','/GNSS/GNSS_ANT','/Host and flash/HOST_RF','/Host and flash/RF_MATCH1','/Host and flash/RF_MATCH2','/Host and flash/BLE_UFL'] else .1
def goodvia(x,y):
 for a,c,r,d,n in vias:
  dist=math.hypot(x-a,y-c)
  if dist<.075+d+.2+.005:return False
  if n!='GND' and dist<r+max(.15+clearance(n),.275)+.005:return False
 for a,c,d,e,r,n,l in tracks:
  if ds(x,y,(a,c),(d,e))<r+max(.15+clearance(n),.275)+.005:return False
 for q,n,_ in pads:
  if dr(x,y,q)<max(.15+clearance(n),.275)+.005:return False
 return True
def goodstub(a,c):
 for i in range(31):
  x=a[0]+(c[0]-a[0])*i/30;y=a[1]+(c[1]-a[1])*i/30
  for d,e,f,g,r,n,l in tracks:
   if l==p.F_Cu and ds(x,y,(d,e),(f,g))<r+.1+clearance(n)+.005:return False
  for q,n,top in pads:
   if top and dr(x,y,q)<.1+clearance(n)+.005:return False
 return True
out=[]
for ref in ['C40','C41','C42']:
 z=next(z for z in fp[ref].Pads() if z.GetNumber()=='2');a=(mm(z.GetPosition().x),mm(z.GetPosition().y));chosen=None
 candidates=[(a[0]-dx,a[1]+dy) for dx in [.5,.6,.7,.8,.9,1.0] for dy in [0,-.1,.1,-.2,.2,-.3,.3]]
 for x,y in candidates:
  if goodvia(x,y) and goodstub(a,(x,y)):
   chosen=[round(x,5),round(y,5)];vias.append((x,y,.15,.075,'GND'));break
 out.append({'ref':ref,'pad':list(a),'via':chosen})
print(json.dumps(out,indent=2))
