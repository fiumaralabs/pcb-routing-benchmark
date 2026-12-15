"""Read measures from the delivered board and its filled polygons, independent of the router."""
import pcbnew as k, json, math, sys
from pathlib import Path
from collections import Counter
pcb=Path('out/c1.kicad_pcb')
dest=k.LoadBoard(str(pcb))
src=k.LoadBoard('hardware/c1/c1.kicad_pcb')
def xy(pt):return [pt.x,pt.y]
def pos(pt):return [round(pt.x/1e6-100,6),round(pt.y/1e6-80,6)]
def inventory(board):
 return {f.GetReference():(f.GetFPIDAsString(),f.GetValue(),f.IsDNP(),sorted((p.GetNumber(),p.GetNetname(),xy(p.GetSize()),xy(p.GetDrillSize()),int(p.GetShape()),p.IsOnLayer(k.F_Cu),p.IsOnLayer(k.B_Cu),p.IsOnLayer(k.F_Paste)) for p in f.Pads())) for f in board.GetFootprints()}
before=inventory(src)
after=inventory(dest)
assert before==after, sorted(r for r in after if before.get(r)!=after[r])
assert len(before)==78 and len(src.GetTracks())==0 and len(src.Zones())==0
assert all(f.GetLayer()==k.F_Cu for f in dest.GetFootprints())
assert dest.GetCopperLayerCount()==6 and dest.GetDesignSettings().GetBoardThickness()==1600000
edge=[o for o in dest.GetDrawings() if o.GetLayer()==k.Edge_Cuts]
assert len(edge)==1 and edge[0].GetShape()==k.SHAPE_T_RECT
assert pos(edge[0].GetStart())==[0,0] and pos(edge[0].GetEnd())==[33,31]
F={f.GetReference():f for f in dest.GetFootprints()}
data={}; paste={};fab={};nmp=0
for ref,f in sorted(F.items()):
 pts=[pos(t) for li in f.GraphicalItems() if li.GetLayer()==k.F_CrtYd and hasattr(li,'GetStart') for t in (li.GetStart(),li.GetEnd())]
 xx=[x for x,y in pts];yy=[y for x,y in pts]
 court=[min(xx),min(yy),max(xx),max(yy)] if pts else []
 pp=[];paste[ref]=[]
 for p in f.Pads():
  w,h=p.GetSize().x/1e6,p.GetSize().y/1e6
  if p.GetOrientationDegrees()%180:w,h=h,w
  if p.IsOnLayer(k.F_Paste):paste[ref].append([*pos(p.GetPosition()),w,h])
  if not p.GetNumber():continue
  nmp+=1
  t=p.GetShape()
  rad=min(w,h)/2 if t in (0,2) else (p.GetRoundRectCornerRadius()/1e6 if t==4 else 0)
  layer='A' if p.GetDrillSize().x else ('F' if p.IsOnLayer(k.F_Cu) else 'B')
  pp.append([ref+'.'+p.GetNumber(),p.GetNetname().split('/')[-1],*pos(p.GetPosition()),w,h,rad,layer,int(t)])
 data[ref]=dict(pos=[*pos(f.GetPosition()),f.GetOrientationDegrees()],court=court,pads=pp)
 fab[ref]=dict(footprint=f.GetFPIDAsString(),value=f.GetValue(),dnp=f.IsDNP())
print('Footprints',len(data),'numbered pads',nmp,'pins in original and saved designs agree',flush=True)
saved_layers=[k.F_Cu,k.In1_Cu,k.In2_Cu,k.In3_Cu,k.In4_Cu,k.B_Cu]
names=[dest.GetLayerName(ll) for ll in saved_layers]
raw=[];vip=[];klen=0;zones=[];zs=[];which=Counter()
for seg in dest.GetTracks():
 name=seg.GetNetname().split('/')[-1]
 if isinstance(seg,k.PCB_VIA):
  w=seg.GetWidth(k.F_Cu)/1e6
  wh=(w,seg.GetDrillValue()/1e6)
  which[str(wh)]+=1
  assert wh in [(.3,.15),(.4,.2)] and seg.GetViaType()==k.VIATYPE_THROUGH
  raw.append((name,'v',w,[pos(seg.GetPosition())]))
  if seg.GetCappingMode()==k.CAPPING_MODE_CAPPED or seg.GetFillingMode()==k.FILLING_MODE_FILLED:
   assert seg.GetCappingMode()==k.CAPPING_MODE_CAPPED and seg.GetFillingMode()==k.FILLING_MODE_FILLED
   vip.append(pos(seg.GetPosition()))
 else:
  w=seg.GetWidth()/1e6
  assert w>=.1
  x,y=xy(seg.GetStart());X,Y=xy(seg.GetEnd())
  assert (x,y)!=(X,Y) and (x==X or y==Y or abs(x-X)==abs(y-Y))
  raw.append((name,saved_layers.index(seg.GetLayer()),w,[pos(seg.GetStart()),pos(seg.GetEnd())]))
  klen+=seg.GetLength()/1e6
print('Lengths', klen,'drill histogram',which,'capped and filled',sorted(vip),flush=True)
for zone in dest.Zones():
 l=zone.GetLayer()
 entry=dict(layer=dest.GetLayerName(l),name=zone.GetZoneName(),net=zone.GetNetname(),rule=zone.GetIsRuleArea())
 if not zone.GetIsRuleArea():
  fill=zone.GetFilledPolysList(l)
  entry['polygons']=fill.OutlineCount()
  assert entry['polygons']>0
  for i in range(fill.OutlineCount()):
   p=fill.COutline(i)
   zs.append([zone.GetNetname(),dest.GetLayerName(l),[pos(p.CPoint(j)) for j in range(p.PointCount())]])
 zones.append(entry)
nets=sorted(n.GetNetname() for n in dest.GetNetsByNetcode().values() if n.GetNetname())
print('Nets',len(nets),'zones',len(zones),'board settings',names,flush=True)
assert len(nets)==126
assert sorted(n.GetNetname() for n in src.GetNetsByNetcode().values() if n.GetNetname())==nets
assert len(vip)==5 and pcb.read_text().count('pad_prop_castellated')==56
assert Path('hardware/c1/c1.kicad_pro').read_bytes()==pcb.with_suffix('.kicad_pro').read_bytes()
for p in Path("hardware/c1").glob("*.kicad_sch"):
 assert p.read_bytes()==(pcb.parent/p.name).read_bytes()
Path('tmp/final-geometry.json').write_text(json.dumps(dict(data=data,nets=nets,paste=paste,bom=fab,numbered_pads=nmp,traces=raw,vip=sorted(vip),zones=zones,layers=names,drills=which,api_length=klen)))
Path('tmp/poly.json').write_text(json.dumps(zs))
