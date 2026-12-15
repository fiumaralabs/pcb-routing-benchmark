from common import *
import math,collections,hashlib
source=p.LoadBoard(str(ROOT/'hardware/c1/c1.kicad_pcb'));b=p.LoadBoard(str(ROOT/'out/c1.kicad_pcb'))
def connections(board):return sorted((f.GetReference(),x.GetNumber(),x.GetNetname()) for f in board.GetFootprints() for x in f.Pads())
assert connections(b)==connections(source),'Pad/net parity changed'
assert len(list(b.GetFootprints()))==78 and all(not f.IsFlipped() for f in b.GetFootprints())
assert b.GetCopperLayerCount()==6
assert (ROOT/'out/c1.kicad_pro').read_bytes()==(ROOT/'hardware/c1/c1.kicad_pro').read_bytes(),'Project rules changed'
j=next(f for f in b.GetFootprints() if f.GetReference()=='J20');j0=next(f for f in source.GetFootprints() if f.GetReference()=='J20')
assert sum(x.GetAttribute()==p.PAD_ATTRIB_PTH for x in j.Pads())==56
def geometry(f):
 return sorted((a.GetNumber(),a.GetPosition().x-f.GetPosition().x,a.GetPosition().y-f.GetPosition().y,a.GetSize().x,a.GetSize().y,a.GetDrillSize().x,a.GetDrillSize().y) for a in f.Pads())
assert geometry(j)==geometry(j0)
edge=[d for d in b.Drawings() if d.GetLayer()==p.Edge_Cuts];assert len(edge)==4
assert all(0<=q.x<=p.FromMM(33) and 0<=q.y<=p.FromMM(31) for d in edge for q in [d.GetStart(),d.GetEnd()])
def rect(item):
 box=item.GetBoundingBox(False,False) if isinstance(item,p.FOOTPRINT) else item.GetBoundingBox()
 return [p.ToMM(x) for x in [box.GetLeft(),box.GetTop(),box.GetRight(),box.GetBottom()]]
minimum=100
for f in b.GetFootprints():
 if f.GetReference()=='J20':continue
 a=rect(f)
 for pad in j.Pads():
  if pad.GetAttribute()!=p.PAD_ATTRIB_PTH:continue
  c=rect(pad);d=math.hypot(max(a[0]-c[2],c[0]-a[2],0),max(a[1]-c[3],c[1]-a[3],0));minimum=min(minimum,d)
assert minimum>=.5,minimum
r=json.load(open(ROOT/'drc.json'))
assert len(r['unconnected_items'])==0 and len(r['schematic_parity'])==0
assert not [x for x in r['violations'] if x['severity']=='error']
for t in b.GetTracks():
 if 'RF50' in t.GetNetClassName():
  assert not isinstance(t,p.PCB_VIA) and t.GetLayer()==p.F_Cu and abs(p.ToMM(t.GetWidth())-.199)<1e-6
 elif not isinstance(t,p.PCB_VIA):assert t.GetLayer() not in [p.In1_Cu,p.In4_Cu],b.GetLayerName(t.GetLayer())
result={'passed':True,'minimum_castellation_keepin_mm':round(minimum,4),'unchanged_project_rules':True,'identical_pad_net_assignments':True,'identical_castellation_geometry_and_order':True,'rf_surface_only_0_199_mm':True,'ground_reference_layers_have_no_signal_tracks':True,'pcb_sha256':hashlib.sha256((ROOT/'out/c1.kicad_pcb').read_bytes()).hexdigest()}
open(ROOT/'verification.json','w').write(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
