"""Run from video-x with KiCad Python. All geometry is in mm, clockwise screen angles."""
from pathlib import Path
from statistics import mean
import json, math, collections, hashlib
import pcbnew as pcb, wx
from shapely.geometry import LineString
app=wx.App(False)
S=Path('../scoring')
def read(name):return json.loads((S/(name+'.json')).read_text())
obj=read('objective')['contestants']

# V4 uses only the scored submissions. Arrange the common parts in a compact
# display tray, then reconstruct the routing by following connected segments.
summary=dict(layers=['F.Cu','In1.Cu','In2.Cu','In3.Cu','In4.Cu','B.Cu'])
def sequence(fps,tracks):
 movable=sorted((f for f in fps if f['ref']!='J20'),key=lambda f:(-len(f['pads']),f['ref']))
 for i,f in enumerate(movable): f['start']=[i,i,0]
 fps.sort(key=lambda f:(-len(f['pads']),f['ref']))
 groups=collections.defaultdict(list)
 for t in tracks:groups[t['net']].append(t)
 tracks.clear()
 cursor=[0,0]
 for net,chain in sorted(groups.items(),key=lambda item:(item[0]=='GND',item[0])):
  while chain:
   _,j,reverse=min((math.dist(cursor,p[side]),j,side=='end') for j,p in enumerate(chain) for side in ['start','end'])
   t=chain.pop(j)
   if reverse:t['start'],t['end']=t['end'],t['start']
   tracks.append(t)
   cursor=t['end']
def xy(v):return [v.x/1e6,v.y/1e6]
def pose(f):return xy(f.GetPosition())+[-f.GetOrientationDegrees()]
def rings(ps,simple=False):
 def ring(c):
  pts=[xy(c.CPoint(i)) for i in range(c.PointCount())]
  if simple and len(pts)>3:pts=list(LineString(pts+[pts[0]]).simplify(.025,preserve_topology=False).coords)[:-1]
  return [[round(x,4),round(y,4)] for x,y in pts]
 return [r for i in range(ps.OutlineCount()) for r in [ring(ps.COutline(i))]+[ring(ps.CHole(i,j)) for j in range(ps.HoleCount(i))] if len(r)>=3]
for key,a in obj.items():
 file=Path('../runs')/key/'out/c1.kicad_pcb'
 assert hashlib.sha256(file.read_bytes()).hexdigest()==a['submission']['board_sha256']
 b=pcb.LoadBoard(str(file))
 ls=[b.GetLayerID(s) for s in summary['layers']]
 ps=pcb.SHAPE_POLY_SET();b.GetBoardPolygonOutlines(ps,False)
 outline=rings(ps)
 fps=[];tracks=[];vias=[];zones=[]
 for f in b.GetFootprints():
  ref=f.GetReference(); f.BuildCourtyardCaches()
  body=rings(f.GetCourtyard(pcb.F_CrtYd)) if ref!='J20' else outline
  pads=[]
  for p in f.Pads():
   shape=p.GetShape()
   pad=dict(id=p.GetNumber(),pos=xy(p.GetPosition()),size=xy(p.GetSize()),angle=-p.GetOrientationDegrees(),shape=shape,
        layer=[j for j,l in enumerate(ls) if p.IsOnLayer(l)],net=p.GetNetname(),drill=xy(p.GetDrillSize())[0],radius=p.GetFrontRoundRectRadiusSize()/1e6)
   if shape==6:
    poly=pcb.SHAPE_POLY_SET();p.TransformShapeToPolygon(poly,ls[0],0,2000,pcb.ERROR_INSIDE);pad['polygon']=rings(poly)
   pads.append(pad)
  if not body:
   x,y=xy(f.GetPosition()); box=f.GetBoundingBox(False,False)
   x,y=xy(box.GetOrigin());w,h=xy(box.GetSize());body=[[[x,y],[x+w,y],[x+w,y+h],[x,y+h]]]
  fps.append(dict(ref=ref,start=pose(f),end=pose(f),body=body,pads=pads))
 for t in b.GetTracks():
  if isinstance(t,pcb.PCB_VIA):
   vias.append(dict(pos=xy(t.GetPosition()),size=t.GetWidth(pcb.F_Cu)/1e6,drill=t.GetDrillValue()/1e6,net=t.GetNetname()))
  else:
   seg=dict(start=xy(t.GetStart()),end=xy(t.GetEnd()),layer=ls.index(t.GetLayer()),width=t.GetWidth()/1e6,net=t.GetNetname(),length=t.GetLength()/1e6)
   if isinstance(t,pcb.PCB_ARC):seg['mid']=xy(t.GetMid())
   tracks.append(seg)
 for z in b.Zones():
  for j,l in enumerate(ls):
   if z.IsOnLayer(l):
    polys=rings(z.GetFilledPolysList(l),True)
    if polys:zones.append(dict(layer=j,net=z.GetNetname(),polys=polys))
 print(key,len(fps),len(tracks),len(vias),len(zones),len([t for t in tracks if 'mid' in t]),flush=True)
 sequence(fps,tracks)
 rt=obj[key]['routing'];assert len(vias)==rt['via_count'] and len(tracks)==rt['segments'] and abs(sum(t['length'] for t in tracks)-rt['track_length_mm'])<.01
 Path('geometry-final/'+key+'.json').write_text(json.dumps(dict(outline=outline,footprints=fps,tracks=tracks,vias=vias,zones=zones,antenna=list(a['rf']['nets'])),separators=(',',':')))
