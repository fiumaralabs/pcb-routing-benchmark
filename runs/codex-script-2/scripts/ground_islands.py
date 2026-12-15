import pcbnew as p,json
b=p.LoadBoard('out/c1.kicad_pcb');z=next(z for z in b.Zones() if z.GetLayer()==p.F_Cu);pol=z.GetFilledPolysList(p.F_Cu)
for i in range(pol.OutlineCount()):
 box=pol.COutline(i).BBox();pads=[f.GetReference()+'.'+q.GetNumber() for f in b.GetFootprints() for q in f.Pads() if q.GetNumber() and q.GetNetname()=='GND' and q.IsOnLayer(p.F_Cu) and pol.Contains(q.GetPosition(),i)];vias=[(p.ToMM(t.GetPosition().x),p.ToMM(t.GetPosition().y)) for t in b.GetTracks() if isinstance(t,p.PCB_VIA) and t.GetNetname()=='GND' and pol.Contains(t.GetPosition(),i)]
 print(i,[p.ToMM(n) for n in [box.GetLeft(),box.GetTop(),box.GetRight(),box.GetBottom()]],'pads',pads,'vias',vias)
print('RATS',b.GetConnectivity().GetRatsnestForNet(b.FindNet('GND').GetNetCode()))
