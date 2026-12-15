import pcbnew,json,math,statistics,collections
from pathlib import Path
root=Path(__file__).resolve().parents[1]
b=pcbnew.LoadBoard(str(root/'out/c1.kicad_pcb'));b.BuildConnectivity()
mm=pcbnew.ToMM
fps=list(b.GetFootprints());tracks=list(b.GetTracks());vias=[t for t in tracks if isinstance(t,pcbnew.PCB_VIA)];segments=[t for t in tracks if not isinstance(t,pcbnew.PCB_VIA)]
netnames=['/Modem and SIM/LTE_ANT','/GNSS/GNSS_ANT','/Host and flash/HOST_RF','/Host and flash/RF_MATCH1','/Host and flash/RF_MATCH2','/Host and flash/BLE_UFL']
planes=[z for z in b.Zones() if z.GetNetname()=='GND' and z.GetLayer()==pcbnew.In1_Cu]
rf={}
for net in netnames:
 ts=[t for t in segments if t.GetNetname()==net];samples=0;bad=0
 for t in ts:
  a=t.GetStart();e=t.GetEnd();dx=e.x-a.x;dy=e.y-a.y;length=math.hypot(dx,dy)
  for i in range(max(1,math.ceil(mm(length)/.05))+1):
   frac=i/max(1,math.ceil(mm(length)/.05))
   for off in [-t.GetWidth()/2,0,t.GetWidth()/2]:
    p=pcbnew.VECTOR2I(round(a.x+dx*frac-dy/length*off),round(a.y+dy*frac+dx/length*off))
    samples+=1;bad+=not any(z.HitTestFilledArea(pcbnew.In1_Cu,p) for z in planes)
 rf[net]={'length_mm':round(sum(mm(t.GetLength()) for t in ts),5),'widths_mm':sorted(set(round(mm(t.GetWidth()),6) for t in ts)),'layers':sorted(set(b.GetLayerName(t.GetLayer()) for t in ts)),'vias':sum(v.GetNetname()==net for v in vias),'ground_reference_samples':samples,'samples_without_In1_GND':bad}
# Distance between axis-aligned courtyard/geometry boxes and edge lands.
def rect(bb):return [mm(bb.GetLeft()),mm(bb.GetTop()),mm(bb.GetRight()),mm(bb.GetBottom())]
def distance(a,c):return math.hypot(max(a[0]-c[2],c[0]-a[2],0),max(a[1]-c[3],c[1]-a[3],0))
j=next(f for f in fps if f.GetReference()=='J20')
edgepads=[p for p in j.Pads() if p.GetAttribute()==pcbnew.PAD_ATTRIB_PTH]
keepin=[]
for f in fps:
 if f==j:continue
 d=min(distance(rect(f.GetBoundingBox(False,False)),rect(p.GetBoundingBox())) for p in edgepads)
 keepin.append({'reference':f.GetReference(),'distance_mm':round(d,5)})
decaps=[]
ics=[(f,p) for f in fps if f.GetReference().startswith('U') for p in f.Pads()]
for f in fps:
 if not f.GetReference().startswith('C'):continue
 for p in f.Pads():
  net=p.GetNetname()
  if net not in ['VIN','VDD_HOST_1V8','MODEM_IO_1V8','/Host and flash/HOST_DECA','/Host and flash/HOST_DECD']:continue
  matches=[(math.hypot(mm(p.GetPosition().x-q.GetPosition().x),mm(p.GetPosition().y-q.GetPosition().y)),u.GetReference(),q.GetNumber()) for u,q in ics if q.GetNetname()==net]
  if matches:
   d,u,n=min(matches);decaps.append({'capacitor':f.GetReference(),'net':net,'nearest_ic':u,'pin':n,'distance_mm':round(d,5)})
inpad=[]
for v in vias:
 at=v.GetPosition()
 for f in fps:
  if f.GetReference()=='J20':continue
  for p in f.Pads():
   if not p.IsOnLayer(pcbnew.F_Cu):continue
   if p.HitTest(at):inpad.append({'via':v.m_Uuid.AsString(),'x':mm(at.x),'y':mm(at.y),'reference':f.GetReference(),'pad':p.GetNumber(),'net':v.GetNetname()})
ref=pcbnew.LoadBoard(str(root/'hardware/c1/c1.kicad_pcb'))
def connections(board):return sorted((f.GetReference(),p.GetNumber(),p.GetNetname()) for f in board.GetFootprints() for p in f.Pads())
edge_points=[p for d in b.GetDrawings() if d.GetLayer()==pcbnew.Edge_Cuts for p in [d.GetStart(),d.GetEnd()]]
outline=[mm(max(p.x for p in edge_points)-min(p.x for p in edge_points)),mm(max(p.y for p in edge_points)-min(p.y for p in edge_points))]
report={'footprints':len(fps),'top_footprints':sum(not f.IsFlipped() for f in fps),'bottom_footprints':sum(f.IsFlipped() for f in fps),'copper_layers':b.GetCopperLayerCount(),'outline_mm':outline,'board_area_mm2':round(outline[0]*outline[1],5),'edge_pad_count':len(edgepads),'edge_pad_pitch_mm':1.27,'unconnected':b.GetConnectivity().GetUnconnectedCount(False),'vias':len(vias),'via_dimensions':dict(collections.Counter(f'{mm(v.GetWidth(pcbnew.F_Cu)):g}/{mm(v.GetDrill()):g}' for v in vias)),'track_segments':len(segments),'track_length_mm':round(sum(mm(t.GetLength()) for t in segments),3),'tracks_per_layer':dict(collections.Counter(b.GetLayerName(t.GetLayer()) for t in segments)),'zones':b.GetAreaCount(),'rf':rf,'pad_net_assignments_preserved':connections(b)==connections(ref),'decoupling_median_mm':round(statistics.median(d['distance_mm'] for d in decaps),4),'decoupling':decaps,'castellation_keepin_min_mm':min(d['distance_mm'] for d in keepin),'castellation_keepin_violations':[d for d in keepin if d['distance_mm']<.5-1e-6],'via_centers_in_top_pads':inpad}
print(json.dumps(report,indent=2))
