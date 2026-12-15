import pcbnew,json
b=pcbnew.LoadBoard('out/c1.kicad_pcb');p=next(iter(next(f for f in b.GetFootprints() if f.GetReference()=='L1').Pads()));poly=p.GetEffectivePolygon(pcbnew.F_Cu)
print(type(poly),[n for n in dir(poly) if n in ['COutline','OutlineCount','CHole','HoleCount']]);o=poly.COutline(0);print('outline',poly.OutlineCount(),'points',o.PointCount())
print([(pcbnew.ToMM(o.CPoint(i).x),pcbnew.ToMM(o.CPoint(i).y)) for i in range(o.PointCount())])
