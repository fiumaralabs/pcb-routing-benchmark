import pcbnew as p,math,json
b=p.LoadBoard('out/c1.kicad_pcb');gnd=b.FindNet('GND').GetNetCode();polys=[z.GetFilledPolysList(p.F_Cu) for z in b.Zones() if z.GetLayer()==p.F_Cu and z.GetNetname()=='GND']
existing=[(p.ToMM(t.GetPosition().x),p.ToMM(t.GetPosition().y)) for t in b.GetTracks() if isinstance(t,p.PCB_VIA)]
points=[]
for t in list(b.GetTracks()):
 if isinstance(t,p.PCB_VIA) or not any(n in t.GetNetname() for n in ['LTE_ANT','GNSS_ANT','HOST_RF','RF_MATCH','BLE_UFL']):continue
 a,c=t.GetStart(),t.GetEnd();ax,ay,cx,cy=[p.ToMM(q) for q in [a.x,a.y,c.x,c.y]];dx,dy=cx-ax,cy-ay;length=math.hypot(dx,dy)
 if length<.45:continue
 count=max(1,math.floor(length/1.0))
 for i in range(count):
  u=(i+.5)/count
  for side in [-1,1]:
   x=round(ax+dx*u-side*.58*dy/length,3);y=round(ay+dy*u+side*.58*dx/length,3)
   if not(.5<x<32.5 and .5<y<30.5):continue
   if min([math.hypot(x-a,y-c) for a,c in existing+points] or [999])<.52:continue
   if not any(poly.Contains(p.VECTOR2I(p.FromMM(x),p.FromMM(y))) for poly in polys):continue
   points.append((x,y))
ids=[]
for x,y in points:
 t=p.PCB_VIA(b);t.SetPosition(p.VECTOR2I(p.FromMM(x),p.FromMM(y)));t.SetWidth(p.FromMM(.35));t.SetDrill(p.FromMM(.15));t.SetViaType(p.VIATYPE_THROUGH);t.SetLayerPair(p.F_Cu,p.B_Cu);t.SetNetCode(gnd);b.Add(t);ids.append(t.m_Uuid.AsString())
json.dump({'candidate_uuids':ids,'candidate_positions':points},open('rf-fence.json','w'),indent=2)
p.ZONE_FILLER(b).Fill(b.Zones());p.SaveBoard('out/c1.kicad_pcb',b);print('Added candidates',len(ids))
