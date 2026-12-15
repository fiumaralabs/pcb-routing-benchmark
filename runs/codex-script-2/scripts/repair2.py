import pcbnew as p
b=p.LoadBoard('out/c1.kicad_pcb');fs={f.GetReference():f for f in b.GetFootprints()}
def v(x,y):return p.VECTOR2I(p.FromMM(x),p.FromMM(y))
def xy(q):return [p.ToMM(q.x),p.ToMM(q.y)]
def pad(r,n):return next(z for z in fs[r].Pads() if z.GetNumber()==n)
def via(x,y,n):
 t=p.PCB_VIA(b);t.SetPosition(v(x,y));t.SetWidth(p.FromMM(.35));t.SetDrill(p.FromMM(.15));t.SetViaType(p.VIATYPE_THROUGH);t.SetLayerPair(p.F_Cu,p.B_Cu);t.SetNetCode(n);t.SetLocked(True);b.Add(t)
def track(n,pts,w=.1):
 for a,c in zip(pts,pts[1:]):
  t=p.PCB_TRACK(b);t.SetStart(v(*a));t.SetEnd(v(*c));t.SetWidth(p.FromMM(w));t.SetNetCode(n);t.SetLayer(p.F_Cu);t.SetLocked(True);b.Add(t)
nets=['/Host and flash/FLASH_MISO','/Host and flash/FLASH_CS','/Carrier pads/CARRIER_UART_RX','/Carrier pads/CARRIER_UART_TX']
for t in list(b.GetTracks()):
 if t.GetNetname() in nets:b.Delete(t)
for t in b.GetTracks():
 if isinstance(t,p.PCB_VIA):continue
 if t.GetNetname()=='/Carrier pads/HOST_nRESET' and t.GetLayer()==p.F_Cu:
  for get,set in [(t.GetStart,t.SetStart),(t.GetEnd,t.SetEnd)]:
   x,y=xy(get())
   if abs(x-32.65)<.001:
    if abs(y-4.74)<.001:set(v(32.68,4.77))
    elif abs(y-5.87)<.001:set(v(32.68,5.84))
  t.SetWidth(p.FromMM(.1));t.SetLocked(True)
m=pad('U5','20').GetNetCode();track(m,[xy(pad('U5','20').GetPosition()),[30.5,24.7],[30.65,24.85]]);via(30.65,24.85,m);via(*xy(pad('U8','2').GetPosition()),m)
for n,pt in [('21',(30.2,25.1)),('23',(30.25,25.9)),('24',(29.9375,26.3))]:
 q=pad('U5',n);track(q.GetNetCode(),[xy(q.GetPosition()),list(pt)]);via(*pt,q.GetNetCode())
via(*xy(pad('U8','1').GetPosition()),pad('U8','1').GetNetCode())
p.ZONE_FILLER(b).Fill(b.Zones());p.SaveBoard('out/c1.kicad_pcb',b);p.SaveBoard('checkpoints/repair2-prerouted.kicad_pcb',b)
