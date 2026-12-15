import json
from pathlib import Path
import pcbnew as p
b=p.LoadBoard('hardware/c1/c1.kicad_pcb')
def xy(v):return {'x':p.ToMM(v.x),'y':-p.ToMM(v.y)}
def bb(v,o):
 return {'offsetFromCenter':{'x':p.ToMM(v.GetCenter().x-o.x),'y':-p.ToMM(v.GetCenter().y-o.y)},'width':p.ToMM(v.GetWidth()),'height':p.ToMM(v.GetHeight())}
parts=[]
for f in b.GetFootprints():
 o=f.GetPosition(); pads=[]
 for i,d in enumerate(f.Pads()):
  pos=d.GetPosition()-o;s=d.GetSize();dr=d.GetDrillSize()
  pads.append({'id':f'{f.GetReference()}:{d.GetNumber()}:{i}','number':d.GetNumber(),'net':d.GetNetname(),'offset':xy(pos),'width':p.ToMM(s.x),'height':p.ToMM(s.y),'rotation':d.GetOrientationDegrees(),'shape':int(d.GetShape()),'radius':p.ToMM(d.GetRoundRectCornerRadius()),'drill':p.ToMM(dr.x),'copper_bounds':bb(d.GetBoundingBox(),o),'layers':[b.GetLayerName(l) for l in d.GetLayerSet().Seq() if p.IsCopperLayer(l)]})
 graphics=[s for s in f.GraphicalItems() if s.GetLayer()==p.F_CrtYd]
 if graphics:
  box=graphics[0].GetBoundingBox()
  for s in graphics[1:]:box.Merge(s.GetBoundingBox())
 else:box=f.GetBoundingBox(False,False)
 keepouts=[]
 for z in f.Zones():
  if z.GetIsRuleArea():
   poly=z.Outline();keepouts.append({'points':[xy(poly.CVertex(i)-o) for i in range(poly.TotalVertices())],'layers':[b.GetLayerName(l) for l in z.GetLayerSet().Seq() if p.IsCopperLayer(l)],'tracks':z.GetDoNotAllowTracks(),'vias':z.GetDoNotAllowVias(),'pour':z.GetDoNotAllowZoneFills()})
 parts.append({'keepouts':keepouts,'ref':f.GetReference(),'value':f.GetValue(),'footprint':str(f.GetFPID().GetLibItemName()),'courtyard':bb(box,o),'pads':pads})
parts.sort(key=lambda f:f['ref'])
project=json.loads(Path('hardware/c1/c1.kicad_pro').read_text())
result={'parts':parts,'netclasses':project['net_settings'],'board':{'width':33,'height':31,'layers':['F.Cu','In1.Cu','In2.Cu','In3.Cu','In4.Cu','B.Cu']}}
Path('input-geometry.json').write_text(json.dumps(result,indent=2))
print('parts',len(parts),'pads',sum(len(f['pads']) for f in parts),'nets',len(set(d['net'] for f in parts for d in f['pads'])))
for f in sorted(parts,key=lambda f:-f['courtyard']['width']*f['courtyard']['height'])[:12]: print(f['ref'],f['courtyard'])
