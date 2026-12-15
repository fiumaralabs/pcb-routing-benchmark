import pcbnew,json
from pathlib import Path
b=pcbnew.LoadBoard('hardware/c1/c1.kicad_pcb')
def xy(p):return {'x':pcbnew.ToMM(p.x),'y':-pcbnew.ToMM(p.y)}
def box(bb,pos):
 return {'offsetFromCenter':{'x':pcbnew.ToMM(bb.GetCenter().x-pos.x),'y':-pcbnew.ToMM(bb.GetCenter().y-pos.y)},'width':pcbnew.ToMM(bb.GetWidth()),'height':pcbnew.ToMM(bb.GetHeight())}
parts=[]
for f in b.GetFootprints():
 pos=f.GetPosition(); pads=[]
 for i,p in enumerate(f.Pads()):
  pp=p.GetPosition()-pos
  pads.append({'id':f'{f.GetReference()}_{i}','number':p.GetNumber(),'net':p.GetNetname(),'offset':xy(pp),'size':{'x':pcbnew.ToMM(p.GetSize().x),'y':pcbnew.ToMM(p.GetSize().y)},'copper_bbox':box(p.GetBoundingBox(),pos),'shape':int(p.GetShape()),'rotation':p.GetOrientationDegrees(),'drill':pcbnew.ToMM(p.GetDrillSize().x),'layers':[b.GetLayerName(l) for l in p.GetLayerSet().Seq()]})
 courtyards=[g.GetBoundingBox() for g in f.GraphicalItems() if g.GetLayer()==pcbnew.F_CrtYd]
 bb=courtyards[0] if courtyards else f.GetBoundingBox(False,False)
 for g in courtyards[1:]:bb.Merge(g)
 zones=[]
 for z in f.Zones():
  polys=[]
  for n in range(z.Outline().OutlineCount()):
   c=z.Outline().COutline(n);polys.append([xy(c.CPoint(i)-pos) for i in range(c.PointCount())])
  zones.append({'tracks':z.GetDoNotAllowTracks(),'vias':z.GetDoNotAllowVias(),'copper':z.GetDoNotAllowZoneFills(),'layers':[b.GetLayerName(l) for l in z.GetLayerSet().Seq()],'polygons':polys})
 parts.append({'zones':zones,'ref':f.GetReference(),'value':f.GetValue(),'footprint':str(f.GetFPID().GetLibItemName()),'pads':pads,'courtyard':box(bb,pos),'bbox':box(f.GetBoundingBox(False,False),pos)})
Path('input-geometry.json').write_text(json.dumps(parts,indent=2))
print('parts',len(parts),'pads',sum(len(p['pads']) for p in parts))
for p in sorted(parts,key=lambda p:-p['courtyard']['width']*p['courtyard']['height'])[:12]:print(p['ref'],p['value'],p['courtyard'])
print('pad shapes',sorted(set(p['shape'] for f in parts for p in f['pads'])))
print('layers',b.GetCopperLayerCount())
