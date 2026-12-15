import pcbnew as p,math,json,re
b=p.LoadBoard('out/c1.kicad_pcb');fs={f.GetReference():f for f in b.GetFootprints()}
def v(x,y):return p.VECTOR2I(p.FromMM(x),p.FromMM(y))
def xy(q):return [p.ToMM(q.x),p.ToMM(q.y)]
def pad(r,n):return next(z for z in fs[r].Pads() if z.GetNumber()==n)
def track(n,pts,w=.127,l=p.F_Cu):
 for a,c in zip(pts,pts[1:]):
  t=p.PCB_TRACK(b);t.SetStart(v(*a));t.SetEnd(v(*c));t.SetWidth(p.FromMM(w));t.SetLayer(l);t.SetNetCode(n);t.SetLocked(True);b.Add(t)
def via(x,y,n,d=.35,dr=.15):
 if any(isinstance(t,p.PCB_VIA) and t.GetNetCode()==n and math.hypot(p.ToMM(t.GetPosition().x)-x,p.ToMM(t.GetPosition().y)-y)<.05 for t in b.GetTracks()):return
 t=p.PCB_VIA(b);t.SetPosition(v(x,y));t.SetWidth(p.FromMM(d));t.SetDrill(p.FromMM(dr));t.SetViaType(p.VIATYPE_THROUGH);t.SetLayerPair(p.F_Cu,p.B_Cu);t.SetNetCode(n);t.SetLocked(True);b.Add(t)
# Put the DECA signal electrode toward its host power pin.
old=pad('C37','2').GetPosition();fs['C37'].SetOrientationDegrees(180)
for t in b.GetTracks():
 if isinstance(t,p.PCB_VIA) and (t.GetPosition()-old).EuclideanNorm()<2000:t.SetPosition(pad('C37','2').GetPosition())
track(pad('U5','33').GetNetCode(),[xy(pad('U5','33').GetPosition()),[26,20.55],[25.72,20.27],xy(pad('C37','1').GetPosition())])
track(pad('U5','28').GetNetCode(),[xy(pad('U5','28').GetPosition()),[28,20.6]],.1)
via(28,20.6,pad('U5','28').GetNetCode())
# Main VIN bypass bank joins the two modem supply pads with broad top copper.
vin=b.FindNet('VIN').GetNetCode();power=b.FindNet('VDD_HOST_1V8').GetNetCode()
x=xy(pad('C4','1').GetPosition())[0]
track(vin,[[x,13.4],[x,16.7]],.5)
for n in ['42','43']:
 q=pad('U3',n);qxy=xy(q.GetPosition());track(vin,[[x,qxy[1]],qxy],.5)
for r in ['C1','C2','C3','C4','C5','C6','C7','C8','U1','U3']:
 for z in fs[r].Pads():
  if z.GetNumber() and z.GetNetname()=='VIN':via(*xy(z.GetPosition()),vin,.4,.2)
for r in ['C9','C30','C31','C32','C33','C34','C43','C80','C81','U5','U8','U10']:
 for z in fs[r].Pads():
  if z.GetNumber() and z.GetNetname()=='VDD_HOST_1V8':via(*xy(z.GetPosition()),power)
# Output feedback pin has a short local route to the output capacitor and plane.
q=pad('U1','6');via(*xy(q.GetPosition()),power,.35,.15)
q=pad('L1','2');via(*xy(q.GetPosition()),power,.4,.2)
def zone(layer,net,pts,priority,name):
 z=p.ZONE(b);z.SetLayer(layer);z.SetNetCode(net);z.SetLocalClearance(p.FromMM(.15));z.SetPadConnection(p.ZONE_CONNECTION_FULL);z.SetMinThickness(p.FromMM(.1));z.SetIslandRemovalMode(p.ISLAND_REMOVAL_MODE_ALWAYS);z.SetAssignedPriority(priority);z.SetZoneName(name);o=z.Outline();o.NewOutline()
 for x,y in pts:o.Append(p.FromMM(x),p.FromMM(y))
 b.Add(z)
rect=[(0,0),(33,0),(33,31),(0,31)]
zone(p.F_Cu,b.FindNet('GND').GetNetCode(),rect,0,'Top grounded coplanar reference')
zone(p.In3_Cu,power,rect,0,'1V8 distribution')
zone(p.In3_Cu,vin,[(0,8),(8,8),(8,29),(3.8,29),(3.8,21),(0,21)],1,'VIN modem and buck supply')
p.ZONE_FILLER(b).Fill(b.Zones());p.SaveBoard('out/c1.kicad_pcb',b);p.SaveBoard('checkpoints/planes-prerouted.kicad_pcb',b)
p.ExportSpecctraDSN(b,'out/planes.dsn')
s=open('out/planes.dsn').read().replace('Via[0-5]_300:150_um','Via[0-5]_350:150_um');s=re.sub(r'(\(circle (?:F.Cu|In[1-4].Cu|B.Cu)) 300\)',r'\1 350)',s)
old=open('out/refined.dsn').read();settings=old[old.index('(autoroute_settings'):old.index('(boundary')].replace('(layer_rule In3.Cu (active on)','(layer_rule In3.Cu (active off)');s=s.replace('(boundary',settings+'(boundary',1)
open('out/planes.dsn','w').write(s)
print('unconnected',b.GetConnectivity().GetUnconnectedCount(False))
