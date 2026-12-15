"""Lossless physical pin table for the tscircuit adapters. Y is up."""
import pcbnew as k,json,sys
b=k.LoadBoard(sys.argv[1] if len(sys.argv)>1 else 'input/hardware/c1/c1.kicad_pcb')
layers={0:'top',4:'inner1',6:'inner2',8:'inner3',10:'inner4',2:'bottom'}
shapes={0:"circle",1:"rect",2:"oval",3:"trapezoid",4:"roundrect",5:"chamfered",6:"custom"}
parts={}
def mm(v): return round(v/1e6,6)
for f in b.GetFootprints():
 r=f.GetReference()
 origin=f.GetPosition()
 def bounds(bb):
  return [mm(bb.GetLeft()-origin.x),mm(origin.y-bb.GetBottom()),mm(bb.GetRight()-origin.x),mm(origin.y-bb.GetTop())]
 box=bounds(f.GetBoundingBox(False))
 cc=f.GetCourtyard(k.F_CrtYd)
 court=bounds(cc.BBox()) if cc.OutlineCount() else box
 pads=[]
 for i,d in enumerate(f.Pads()):
  pos=d.GetPosition()-origin
  p=dict(id=r+'.'+d.GetNumber()+':'+str(i),ref=r,number=d.GetNumber(),net=d.GetNetname(),pin=d.GetPinFunction(),x=mm(pos.x),y=-mm(pos.y),rotation=d.GetOrientationDegrees(),sx=mm(d.GetSizeX()),sy=mm(d.GetSizeY()),layers=[l for j,l in layers.items() if d.IsOnLayer(j)],shape=shapes[d.GetFrontShape()],radius=mm(d.GetFrontRoundRectRadiusSize()),drill=mm(d.GetDrillSizeX()),uuid=d.m_Uuid.AsString())
  if p['shape']=='custom':
   poly=d.GetCustomShapeAsPolygon()
   outline=poly.Outline(0)
   p['polygon']=[[mm(outline.CPoint(z).x),-mm(outline.CPoint(z).y)] for z in range(outline.PointCount())]
   p['bbox']=bounds(d.GetBoundingBox())
  pads.append(p)
 parts[r]=dict(ref=r,value=f.GetValue(),uuid=f.m_Uuid.AsString(),footprint=f.GetFPIDAsString(),box=box,court=court,pads=pads,dnp=f.IsDNP(),flipped=f.IsFlipped(),rotation=f.GetOrientationDegrees(),at=[mm(origin.x),mm(origin.y)])
print(json.dumps(dict(sorted(parts.items())),indent=1))
