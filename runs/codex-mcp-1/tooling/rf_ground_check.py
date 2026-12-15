import pcbnew,math,json
b=pcbnew.LoadBoard('out/c1.kicad_pcb');mm=pcbnew.ToMM
zones=[z for z in b.Zones() if z.GetNetname()=='GND' and z.GetLayer()==pcbnew.In1_Cu]
for t in b.GetTracks():
 if isinstance(t,pcbnew.PCB_VIA) or t.GetNetname()!='/Modem and SIM/LTE_ANT':continue
 a,e=t.GetStart(),t.GetEnd();dx,dy=e.x-a.x,e.y-a.y;L=math.hypot(dx,dy)
 for i in range(math.ceil(mm(L)/.1)+1):
  frac=i/math.ceil(mm(L)/.1);p=pcbnew.VECTOR2I(round(a.x+dx*frac),round(a.y+dy*frac))
  if not any(z.HitTestFilledArea(pcbnew.In1_Cu,p) for z in zones):print('No ground',mm(p.x),mm(p.y))
for f in b.GetFootprints():
 if f.GetReference()=='J1':
  for z in f.Zones():print('J1keepout',list(z.GetLayerSet().Seq()))
for z in zones:
 print('GND area',z.GetFilledArea(),'bbox',mm(z.GetBoundingBox().GetLeft()),mm(z.GetBoundingBox().GetRight()))
