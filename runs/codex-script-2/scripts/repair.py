import pcbnew as p,math
b=p.LoadBoard('out/c1.kicad_pcb');fs={f.GetReference():f for f in b.GetFootprints()}
def v(x,y):return p.VECTOR2I(p.FromMM(x),p.FromMM(y))
def xy(q):return [p.ToMM(q.x),p.ToMM(q.y)]
def pad(r,n):return next(z for z in fs[r].Pads() if z.GetNumber()==n)
def via(x,y,n):
 t=p.PCB_VIA(b);t.SetPosition(v(x,y));t.SetWidth(p.FromMM(.35));t.SetDrill(p.FromMM(.15));t.SetViaType(p.VIATYPE_THROUGH);t.SetLayerPair(p.F_Cu,p.B_Cu);t.SetNetCode(n);t.SetLocked(True);b.Add(t)
def track(n,pts,w=.1,layer=p.F_Cu):
 for a,c in zip(pts,pts[1:]):
  t=p.PCB_TRACK(b);t.SetStart(v(*a));t.SetEnd(v(*c));t.SetWidth(p.FromMM(w));t.SetNetCode(n);t.SetLayer(layer);t.SetLocked(True);b.Add(t)
for t in b.GetTracks():
 if isinstance(t,p.PCB_VIA):continue
 for get,set in [(t.GetStart,t.SetStart),(t.GetEnd,t.SetEnd)]:
  x,y=xy(get())
  if abs(x-32.7059)<.001:
   if abs(y-4.7959)<.001:set(v(32.65,4.74))
   elif abs(y-5.8141)<.001:set(v(32.65,5.87))
via(24.75,9.7,b.FindNet('GND').GetNetCode())
miso=pad('U5','20').GetNetCode();track(miso,[xy(pad('U5','20').GetPosition()),[30.4,24.7],[30.55,24.85]])
via(30.55,24.85,miso);via(*xy(pad('U8','2').GetPosition()),miso)
for t in b.GetTracks():
 if 'HOST_DCC' in t.GetNetname():print('DCC',type(t).__name__, b.GetLayerName(t.GetLayer()),xy(t.GetPosition()) if isinstance(t,p.PCB_VIA) else (xy(t.GetStart()),xy(t.GetEnd()),p.ToMM(t.GetWidth())))
p.ZONE_FILLER(b).Fill(b.Zones());p.SaveBoard('out/c1.kicad_pcb',b);p.SaveBoard('checkpoints/repair-prerouted.kicad_pcb',b)
