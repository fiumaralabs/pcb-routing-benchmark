import pcbnew,math
b=pcbnew.LoadBoard('out/c1.kicad_pcb');mm=pcbnew.ToMM
for z in b.Zones():
 if z.GetLayer()==pcbnew.In1_Cu:
  poly=z.GetFilledPolysList(pcbnew.In1_Cu);o=poly.COutline(0);pts=[(mm(o.CPoint(j).x),mm(o.CPoint(j).y)) for j in range(o.PointCount())]
  print('Outline source',[(mm(z.Outline().COutline(0).CPoint(i).x),mm(z.Outline().COutline(0).CPoint(i).y)) for i in range(z.Outline().COutline(0).PointCount())])
  print('Nearby vertices',[(i,x,y) for i,(x,y) in enumerate(pts) if math.hypot(x-5.3,y-6.3)<1.0][:80])
