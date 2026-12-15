import pcbnew,json
from pathlib import Path
b=pcbnew.LoadBoard(str(Path(__file__).resolve().parents[1]/'out/c1.kicad_pcb'))
mm=pcbnew.ToMM
result={'pads':[],'traces':[],'vias':[],'keepouts':[]}
for f in b.GetFootprints():
 for p in f.Pads():
  if not p.GetNumber():continue
  for layer in [pcbnew.F_Cu,pcbnew.B_Cu]:
   if not p.IsOnLayer(layer):continue
   poly=p.GetEffectivePolygon(layer)
   points=[]
   for i in range(poly.OutlineCount()):
    o=poly.COutline(i);points.append([[mm(o.CPoint(j).x),mm(o.CPoint(j).y)] for j in range(o.PointCount())])
   result['pads'].append({'ref':f.GetReference(),'number':p.GetNumber(),'net':p.GetNetname(),'layer':b.GetLayerName(layer),'xy':[mm(p.GetPosition().x),mm(p.GetPosition().y)],'polygons':points})
for t in b.GetTracks():
 if isinstance(t,pcbnew.PCB_VIA):result['vias'].append({'uuid':t.m_Uuid.AsString(),'net':t.GetNetname(),'xy':[mm(t.GetPosition().x),mm(t.GetPosition().y)],'diameter':mm(t.GetWidth(pcbnew.F_Cu)),'drill':mm(t.GetDrill())})
 else:result['traces'].append({'uuid':t.m_Uuid.AsString(),'net':t.GetNetname(),'layer':b.GetLayerName(t.GetLayer()),'width':mm(t.GetWidth()),'start':[mm(t.GetStart().x),mm(t.GetStart().y)],'end':[mm(t.GetEnd().x),mm(t.GetEnd().y)]})
print(json.dumps(result))
