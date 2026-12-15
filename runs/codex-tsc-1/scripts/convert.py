import json,sys,math,shutil
from pathlib import Path
import pcbnew as p
label=sys.argv[1] if len(sys.argv)>1 else 'ring7'
routefile=Path(sys.argv[2]) if len(sys.argv)>2 and sys.argv[2]!='-' else None
output=Path(sys.argv[3]) if len(sys.argv)>3 else Path('out/c1.kicad_pcb')
placements=json.loads(Path(f'attempts/{label}/placement.json').read_text())
b=p.LoadBoard('hardware/c1/c1.kicad_pcb')
def v(x,y):return p.VECTOR2I(round((100+x)*1e6),round((100-y)*1e6))
def pad_signature(b):return sorted((f.GetReference(),d.GetNumber(),d.GetNetname(),int(d.GetShape()),d.GetSize().x,d.GetSize().y,d.GetDrillSize().x,d.GetDrillSize().y) for f in b.GetFootprints() for d in f.Pads())
before=pad_signature(b)
for f in b.GetFootprints():
 q=placements[f.GetReference()];f.SetOrientationDegrees(q['rotation']);f.SetPosition(v(q['x'],q['y']))
for a,z in [((-16.5,-15.5),(16.5,-15.5)),((16.5,-15.5),(16.5,15.5)),((16.5,15.5),(-16.5,15.5)),((-16.5,15.5),(-16.5,-15.5))]:
 s=p.PCB_SHAPE();s.SetShape(p.SHAPE_T_SEGMENT);s.SetStart(v(*a));s.SetEnd(v(*z));s.SetLayer(p.Edge_Cuts);s.SetWidth(p.FromMM(.05));b.Add(s)
nets={n.GetNetname():n.GetNetCode() for n in b.GetNetsByNetcode().values()}
layers={'top':p.F_Cu,'inner1':p.In1_Cu,'inner2':p.In2_Cu,'inner3':p.In3_Cu,'inner4':p.In4_Cu,'bottom':p.B_Cu}
route=json.loads(routefile.read_text()) if routefile and routefile.exists() else {}
connections={c['name']:c.get('netConnectionName',c.get('rootConnectionName',c['name'])) for c in route.get('connections',[])}
via_keys=set();segments=0
for trace in route.get('traces',[]):
 net=trace.get('connection_name',trace.get('source_trace_id'));net=connections.get(net,net)
 if net not in nets:
  candidates=[n for n in nets if n and (str(net).startswith(n+'_') or str(net).startswith(n+':'))]
  if not candidates:raise ValueError(f'No original net for {net}')
  net=max(candidates,key=len)
 points=trace['route'];previous=None
 for q in points:
  if q['route_type']=='wire':
   if previous and previous.get('layer')==q['layer'] and math.hypot(previous['x']-q['x'],previous['y']-q['y'])>1e-7:
    t=p.PCB_TRACK(b);t.SetStart(v(previous['x'],previous['y']));t.SetEnd(v(q['x'],q['y']));t.SetWidth(p.FromMM(q.get('width',.1)));t.SetLayer(layers[q['layer']]);t.SetNetCode(nets[net]);b.Add(t);segments+=1
   previous=q
  elif q['route_type']=='via':
   key=(round(q['x'],6),round(q['y'],6),net)
   if key not in via_keys:
    via_keys.add(key);t=p.PCB_VIA(b);t.SetPosition(v(q['x'],q['y']));t.SetWidth(p.FromMM(q.get('via_diameter',.3)));t.SetDrill(p.FromMM(q.get('via_hole_diameter',.15)));t.SetViaType(p.VIATYPE_THROUGH);t.SetLayerPair(p.F_Cu,p.B_Cu);t.SetNetCode(nets[net]);b.Add(t)
   # Keep the transition endpoint for either standard SRJ wire-via-wire encoding.
   previous={'x':q['x'],'y':q['y'],'layer':q['to_layer']}
  elif q['route_type']=='through_obstacle':
   previous={'x':q['end']['x'],'y':q['end']['y'],'layer':q['to_layer']}
  else:raise ValueError('Unexpected routing primitive '+q['route_type'])
copperfile=Path(sys.argv[4]) if len(sys.argv)>4 else None
zone_count=0;stitch_count=0
if copperfile and copperfile.exists():
 for elm in json.loads(copperfile.read_text()):
  if elm['type']=='pcb_via':
   t=p.PCB_VIA(b);t.SetPosition(v(elm['x'],elm['y']));t.SetWidth(p.FromMM(elm['outer_diameter']));t.SetDrill(p.FromMM(elm['hole_diameter']));t.SetViaType(p.VIATYPE_THROUGH);t.SetLayerPair(p.F_Cu,p.B_Cu);t.SetNetCode(nets[elm['source_net_id']]);b.Add(t);stitch_count+=1
  elif elm['type']=='pcb_copper_pour':
   z=p.ZONE(b);z.SetLayer(layers[elm['layer']]);z.SetNetCode(nets[elm['source_net_id']]);poly=z.Outline();poly.NewOutline()
   for q in elm['brep_shape']['outer_ring']['vertices']:poly.Append(v(q['x'],q['y']),0,-1)
   for ring in elm['brep_shape']['inner_rings']:
    hi=poly.NewHole(0)
    for q in ring['vertices']:poly.Append(v(q['x'],q['y']),0,hi)
   z.SetLocalClearance(p.FromMM(.15));z.SetMinThickness(p.FromMM(.1));z.SetAssignedPriority(elm.get('priority',0));z.SetPadConnection(p.ZONE_CONNECTION_FULL)
   fill=p.SHAPE_POLY_SET(poly);fill.Fracture();z.SetFilledPolysList(layers[elm['layer']],fill);z.SetIsFilled(True);z.SetFillFlag(layers[elm['layer']],True);b.Add(z);zone_count+=1

assert pad_signature(b)==before
output.parent.mkdir(parents=True,exist_ok=True);p.SaveBoard(str(output),b)
print(json.dumps({'board':str(output),'footprints':len(list(b.GetFootprints())),'segments':segments,'vias':len(via_keys),'stitch_vias':stitch_count,'zones':zone_count,'net_and_pad_geometry_preserved':True}))
