import pcbnew,json,sys,math
from pathlib import Path
source=pcbnew.LoadBoard('hardware/c1/c1.kicad_pcb');board=pcbnew.LoadBoard(sys.argv[1]);placement=json.load(open(sys.argv[2]));expected={p['componentId']:p for p in placement};expected['J20']={'center':{'x':0,'y':0},'ccwRotationOffset':0}
a={f.GetReference():f for f in source.GetFootprints()};b={f.GetReference():f for f in board.GetFootprints()};fail=[]
for ref,f in a.items():
 g=b.get(ref)
 if not g:fail.append([ref,'missing']);continue
 p=expected.get(ref)
 if not p:fail.append([ref,'missing automatic placement']);continue
 angle=p.get('ccwRotationDegrees',p.get('ccwRotationOffset',0))
 if abs(pcbnew.ToMM(g.GetPosition().x)-50-p['center']['x'])>2e-6 or abs(50-pcbnew.ToMM(g.GetPosition().y)-p['center']['y'])>2e-6 or abs((g.GetOrientationDegrees()-angle+180)%360-180)>1e-6:fail.append([ref,'automatic placement mismatch'])
 if g.GetLayer()!=pcbnew.F_Cu:fail.append([ref,'not top'])
 if f.GetAttributes()!=g.GetAttributes():fail.append([ref,'footprint attributes/DNP changed'])
 if f.GetValue()!=g.GetValue() or (f.GetFPID().GetLibNickname(),f.GetFPID().GetLibItemName())!=(g.GetFPID().GetLibNickname(),g.GetFPID().GetLibItemName()):fail.append([ref,'footprint identity changed'])
 fp={x.m_Uuid.AsString():x for x in f.Pads()};gp={x.m_Uuid.AsString():x for x in g.Pads()}
 if fp.keys()!=gp.keys():fail.append([ref,'pad set changed']);continue
 for uid,x in fp.items():
  y=gp[uid]
  attrs=['GetNumber','GetNetname','GetShape','GetAttribute']
  if any(getattr(x,k)()!=getattr(y,k)() for k in attrs) or (x.GetSize().x,x.GetSize().y)!=(y.GetSize().x,y.GetSize().y) or (x.GetDrillSize().x,x.GetDrillSize().y)!=(y.GetDrillSize().x,y.GetDrillSize().y) or list(x.GetLayerSet().Seq())!=list(y.GetLayerSet().Seq()):fail.append([ref,x.GetNumber(),'pad geometry or net changed'])
  dx=pcbnew.ToMM(x.GetPosition().x-f.GetPosition().x);dy=-pcbnew.ToMM(x.GetPosition().y-f.GetPosition().y);r=math.radians(angle-f.GetOrientationDegrees());ex=dx*math.cos(r)-dy*math.sin(r);ey=dx*math.sin(r)+dy*math.cos(r)
  if abs(pcbnew.ToMM(y.GetPosition().x-g.GetPosition().x)-ex)>3e-6 or abs(-pcbnew.ToMM(y.GetPosition().y-g.GetPosition().y)-ey)>3e-6:fail.append([ref,x.GetNumber(),'pad transform changed'])
out={'passed':not fail,'failures':fail,'original_footprints':len(a),'output_footprints':len(b),'input_pads':sum(len(list(f.Pads())) for f in a.values()),'output_pads':sum(len(list(f.Pads())) for f in b.values()),'all_top':all(f.GetLayer()==pcbnew.F_Cu for f in b.values()),'copper_layers':board.GetCopperLayerCount(),'J20_position_mm':[pcbnew.ToMM(b['J20'].GetPosition().x),pcbnew.ToMM(b['J20'].GetPosition().y)],'J20_castellations':sum(p.GetDrillSize().x>0 for p in b['J20'].Pads()),'project_unchanged':Path(sys.argv[1]).with_suffix('.kicad_pro').read_bytes()==Path('hardware/c1/c1.kicad_pro').read_bytes()}
Path(sys.argv[3]).write_text(json.dumps(out,indent=2));print(json.dumps(out))
