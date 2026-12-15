import pcbnew,math
b=pcbnew.LoadBoard('out/c1.kicad_pcb');mm=pcbnew.ToMM
for t in b.GetTracks():
 if isinstance(t,pcbnew.PCB_VIA):
  p=t.GetPosition();x,y=mm(p.x),mm(p.y)
  if math.hypot(x-5.3,y-6.3)<2:print(t.GetNetname(),x,y,mm(t.GetWidth(pcbnew.F_Cu)),mm(t.GetDrill()),t.m_Uuid.AsString())
for z in b.Zones():
 if z.GetLayer()==pcbnew.In1_Cu:
  poly=z.GetFilledPolysList(pcbnew.In1_Cu)
  print('polygons',poly.OutlineCount(),poly.HoleCount(0))
  for i in range(poly.HoleCount(0)):
   h=poly.CHole(0,i);ps=[(mm(h.CPoint(j).x),mm(h.CPoint(j).y)) for j in range(h.PointCount())]
   if any(math.hypot(x-5.3,y-6.3)<1 for x,y in ps):print('Hole',ps[:80])
