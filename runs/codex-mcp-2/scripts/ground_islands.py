import pcbnew as p,math
b=p.LoadBoard('out/c1.kicad_pcb');z=next(z for z in b.Zones() if z.GetLayer()==p.F_Cu);pol=z.GetFilledPolysList(p.F_Cu)
vs=[v for v in b.GetTracks() if isinstance(v,p.PCB_VIA) and v.GetNetname()=='GND']
for i in range(pol.OutlineCount()):
 c=pol.Outline(i);v=[(round(p.ToMM(v.GetPosition().x),4),round(p.ToMM(v.GetPosition().y),4)) for v in vs if c.PointInside(v.GetPosition())]
 if not v:
  q=c.BBox();print(i,[round(p.ToMM(a),4) for a in [q.GetX(),q.GetY(),q.GetRight(),q.GetBottom()]])
for v in b.GetTracks():
 q=v.GetPosition()
 if isinstance(v,p.PCB_VIA) and abs(p.ToMM(q.x)-28.3)<1 and abs(p.ToMM(q.y)-23.7)<1:print('VIA',v.GetNetname(),p.ToMM(q.x),p.ToMM(q.y),v.m_Uuid.AsString())
