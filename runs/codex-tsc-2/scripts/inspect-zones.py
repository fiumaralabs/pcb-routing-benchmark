import pcbnew,json
b=pcbnew.LoadBoard('hardware/c1/c1.kicad_pcb')
for f in b.GetFootprints():
 zs=list(f.Zones())
 if zs:
  print(f.GetReference(),len(zs))
  for z in zs:
   print('keepout',z.GetIsRuleArea(),'tracks',z.GetDoNotAllowTracks(),'vias',z.GetDoNotAllowVias(),'pads',z.GetDoNotAllowPads(),'layers',list(z.GetLayerSet().Seq()))
   p=z.Outline()
   for n in range(p.OutlineCount()):
    c=p.COutline(n);print([(pcbnew.ToMM(c.CPoint(i).x-f.GetPosition().x),-pcbnew.ToMM(c.CPoint(i).y-f.GetPosition().y)) for i in range(c.PointCount())])
