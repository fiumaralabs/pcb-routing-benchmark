import pcbnew,json,sys,math,os
from pathlib import Path
placement=Path(sys.argv[1]);out=Path(sys.argv[2]);routes=Path(sys.argv[3]) if len(sys.argv)>3 else None
b=pcbnew.LoadBoard('hardware/c1/c1.kicad_pcb')
def pt(x,y):return pcbnew.VECTOR2I(pcbnew.FromMM(50+x),pcbnew.FromMM(50-y))
positions={p['componentId']:p for p in json.loads(placement.read_text())}
positions['J20']={'center':{'x':0,'y':0},'ccwRotationOffset':0}
for f in list(b.GetFootprints()):
 p=positions.get(f.GetReference())
 if not p:
  b.Remove(f);continue
 f.SetOrientationDegrees(p.get('ccwRotationDegrees',p.get('ccwRotationOffset',0)))
 f.SetPosition(pt(**p['center']))
for a,z in [((-16.5,-15.5),(16.5,-15.5)),((16.5,-15.5),(16.5,15.5)),((16.5,15.5),(-16.5,15.5)),((-16.5,15.5),(-16.5,-15.5))]:
 s=pcbnew.PCB_SHAPE();s.SetShape(pcbnew.SHAPE_T_SEGMENT);s.SetStart(pt(*a));s.SetEnd(pt(*z));s.SetLayer(pcbnew.Edge_Cuts);s.SetWidth(pcbnew.FromMM(.05));b.Add(s)
if routes:
 data=json.loads(routes.read_text());nets={str(n.GetNetname()):n.GetNetCode() for n in b.GetNetsByNetcode().values()}; layers={'top':pcbnew.F_Cu,'inner1':pcbnew.In1_Cu,'inner2':pcbnew.In2_Cu,'inner3':pcbnew.In3_Cu,'inner4':pcbnew.In4_Cu,'bottom':pcbnew.B_Cu};vias=set()
 for trace in data.get('traces',[]):
  net=trace.get('net',trace.get('connection_name'));net=data.get('connectionNetMap',{}).get(net,net)
  if net not in nets:
   candidates=sorted((n for n in nets if n and net.startswith(n+'_')),key=len,reverse=True)
   if not candidates:raise ValueError(f'Unmapped trace {net}')
   net=candidates[0]
  prev=None
  for r in trace['route']:
   if r['route_type']=='via':
    key=(nets[net],round(r['x'],6),round(r['y'],6))
    if key not in vias:
     v=pcbnew.PCB_VIA(b);v.SetPosition(pt(r['x'],r['y']));v.SetWidth(pcbnew.FromMM(r.get('via_diameter',.3)));v.SetDrill(pcbnew.FromMM(r.get('via_hole_diameter',.15)));v.SetViaType(pcbnew.VIATYPE_THROUGH);v.SetLayerPair(pcbnew.F_Cu,pcbnew.B_Cu);v.SetNetCode(nets[net]);b.Add(v);vias.add(key)
    prev=None
   elif r['route_type']=='wire':
    if prev and prev['layer']==r['layer'] and math.hypot(prev['x']-r['x'],prev['y']-r['y'])>1e-7:
     t=pcbnew.PCB_TRACK(b);t.SetStart(pt(prev['x'],prev['y']));t.SetEnd(pt(r['x'],r['y']));t.SetWidth(pcbnew.FromMM(prev['width']));t.SetLayer(layers[data.get('physicalLayerMap',{}).get(r['layer'],r['layer'])]);t.SetNetCode(nets[net]);b.Add(t)
    prev=r
   elif r['route_type']=='through_obstacle':prev=None
   else:raise ValueError(r)
out.parent.mkdir(exist_ok=True,parents=True);pcbnew.SaveBoard(str(out),b)
out.with_suffix('.kicad_pro').write_bytes(Path('hardware/c1/c1.kicad_pro').read_bytes())
print(out)
