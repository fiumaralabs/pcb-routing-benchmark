import pcbnew as p,sys,math
b=p.LoadBoard('out/c1.kicad_pcb')
rf=lambda t:any(n in t.GetNetname() for n in ['LTE_ANT','GNSS_ANT','HOST_RF','RF_MATCH','BLE_UFL'])
rftracks=[(t.GetStart(),t.GetEnd(),t.GetWidth(),t.GetNetCode(),t.GetLayer()) for t in b.GetTracks() if rf(t) and not isinstance(t,p.PCB_VIA)]
print('import',p.ImportSpecctraSES(b,sys.argv[1] if len(sys.argv)>1 else 'out/c1.ses'))
for t in list(b.GetTracks()):
 if rf(t) or t.GetNetname().startswith('unconnected-') or (isinstance(t,p.PCB_VIA) and math.hypot(p.ToMM(t.GetPosition().x)-2.5,p.ToMM(t.GetPosition().y)-1.025)<.01):b.Delete(t)
for a,c,w,n,l in rftracks:
 t=p.PCB_TRACK(b);t.SetStart(a);t.SetEnd(c);t.SetWidth(w);t.SetNetCode(n);t.SetLayer(l);t.SetLocked(True);b.Add(t)
z=p.ZONE(b);z.SetLayer(p.F_Cu);z.SetNetCode(b.FindNet('GND').GetNetCode());z.SetLocalClearance(p.FromMM(.15));z.SetPadConnection(p.ZONE_CONNECTION_FULL);z.SetMinThickness(p.FromMM(.1));o=z.Outline();o.NewOutline()
for x,y in [(0,0),(33,0),(33,31),(0,31)]:o.Append(p.FromMM(x),p.FromMM(y))
b.Add(z);p.ZONE_FILLER(b).Fill(b.Zones());p.SaveBoard('out/c1.kicad_pcb',b);p.SaveBoard('checkpoints/first-routed.kicad_pcb',b)
print('tracks',len(list(b.GetTracks())),'unrouted',b.GetConnectivity().GetUnconnectedCount(False))
