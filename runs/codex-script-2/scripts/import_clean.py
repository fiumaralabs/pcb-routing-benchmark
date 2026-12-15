import pcbnew as p,sys,math,json
b=p.LoadBoard('out/c1.kicad_pcb')
rf=lambda t:any(n in t.GetNetname() for n in ['LTE_ANT','GNSS_ANT','HOST_RF','RF_MATCH','BLE_UFL'])
rftracks=[(t.GetStart(),t.GetEnd(),t.GetWidth(),t.GetNetCode(),t.GetLayer()) for t in b.GetTracks() if rf(t) and not isinstance(t,p.PCB_VIA)]
gndpos={(round(t.GetPosition().x/1000),round(t.GetPosition().y/1000)) for t in b.GetTracks() if isinstance(t,p.PCB_VIA) and t.GetNetname()=='GND'}
print('import',p.ImportSpecctraSES(b,sys.argv[1]))
removed=0
for t in list(b.GetTracks()):
 if rf(t) or t.GetNetname().startswith('unconnected-') or (t.GetNetname()=='GND' and (not isinstance(t,p.PCB_VIA) or (round(t.GetPosition().x/1000),round(t.GetPosition().y/1000)) not in gndpos)):
  b.Delete(t);removed+=1
for a,c,w,n,l in rftracks:
 t=p.PCB_TRACK(b);t.SetStart(a);t.SetEnd(c);t.SetWidth(w);t.SetNetCode(n);t.SetLayer(l);t.SetLocked(True);b.Add(t)
# Remove segments wholly contained in another segment of the same net and layer.
def contained(t,u):
 a,c=t.GetStart(),t.GetEnd();d,e=u.GetStart(),u.GetEnd();dx,dy=e.x-d.x,e.y-d.y
 return all(abs((q.x-d.x)*dy-(q.y-d.y)*dx)<100000 for q in [a,c]) and all(min(d.x,e.x)<=q.x<=max(d.x,e.x) and min(d.y,e.y)<=q.y<=max(d.y,e.y) for q in [a,c])
for t in list(b.GetTracks()):
 if isinstance(t,p.PCB_VIA):continue
 for u in list(b.GetTracks()):
  if isinstance(u,p.PCB_VIA) or u==t or t.GetNetCode()!=u.GetNetCode() or t.GetLayer()!=u.GetLayer() or t.GetWidth()!=u.GetWidth():continue
  if u.GetLength()>t.GetLength() and contained(t,u):b.Delete(t);removed+=1;break
if not any(z.GetLayer()==p.F_Cu for z in b.Zones()):
 z=p.ZONE(b);z.SetLayer(p.F_Cu);z.SetNetCode(b.FindNet('GND').GetNetCode());z.SetLocalClearance(p.FromMM(.15));z.SetPadConnection(p.ZONE_CONNECTION_FULL);z.SetMinThickness(p.FromMM(.1));z.SetIslandRemovalMode(p.ISLAND_REMOVAL_MODE_ALWAYS);o=z.Outline();o.NewOutline()
 for x,y in [(0,0),(33,0),(33,31),(0,31)]:o.Append(p.FromMM(x),p.FromMM(y))
 b.Add(z)
p.ZONE_FILLER(b).Fill(b.Zones());p.SaveBoard('out/c1.kicad_pcb',b);p.SaveBoard('checkpoints/refined-routed.kicad_pcb',b)
print('removed',removed,'tracks',len(list(b.GetTracks())),'unrouted',b.GetConnectivity().GetUnconnectedCount(False))
