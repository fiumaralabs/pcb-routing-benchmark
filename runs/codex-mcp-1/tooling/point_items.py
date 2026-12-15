import pcbnew
b=pcbnew.LoadBoard('out/c1.kicad_pcb');p=pcbnew.VECTOR2I(pcbnew.FromMM(5.3),pcbnew.FromMM(6.3))
for f in b.GetFootprints():
 for z in f.Zones():print('fpzone',f.GetReference(),list(z.GetLayerSet().Seq()),z.GetIsRuleArea())
 for g in f.GraphicalItems():
  if g.HitTest(p,pcbnew.FromMM(.5)):print('graphic',f.GetReference(),g.GetLayerName(),g.GetClass())
 for pad in f.Pads():
  if pad.HitTest(p,pcbnew.FromMM(.5)):print('pad',f.GetReference(),pad.GetNumber(),pad.GetNetname(),list(pad.GetLayerSet().Seq()))
for g in b.GetDrawings():
 if g.HitTest(p,pcbnew.FromMM(.5)):print('drawing',g.GetLayerName(),g.GetClass())
