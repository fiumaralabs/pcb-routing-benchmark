import json,sys,subprocess,time
from pathlib import Path
import pcbnew as p
label=sys.argv[1] if len(sys.argv)>1 else 'balanced8'
route_name=sys.argv[2] if len(sys.argv)>2 else 'five-ground1'
root=Path.cwd();frame_dir=root/'frames';frame_dir.mkdir(exist_ok=True)
boardpath=root/'out/c1.kicad_pcb';source=root/f'attempts/{label}/{route_name}'
placements=json.loads((root/f'attempts/{label}/placement.json').read_text())
start=(root/'hardware').stat().st_birthtime
base=p.LoadBoard(str(boardpath));nets=sorted({t.GetNetname() for t in base.GetTracks()})
rf=[n['pattern'] for n in json.loads((root/'input-geometry.json').read_text())['netclasses']['netclass_patterns'] if n['netclass']=='RF50']
nets.sort(key=lambda n:(0 if n in rf else 1 if n in ['VIN','VDD_HOST_1V8'] else 3 if n=='GND' else 2,n))
copper=json.loads((source/'copper.circuit.json').read_text())
stitches={(round((100+x['x'])*1e6),round((100-x['y'])*1e6),x['source_net_id']) for x in copper if x['type']=='pcb_via'}
route_status=json.loads((source/'status.json').read_text());route_end=(source/'route-output.json').stat().st_mtime;route_start=route_end-route_status['seconds']
index=0;temporary=frame_dir/'.current.kicad_pcb'
log=(frame_dir/'log.jsonl').open('w');exportlog=(root/'logs/frames-export.log').open('w')
def emit(board,phase,step,t,placed,reconstructed,source_name):
 global index
 p.SaveBoard(str(temporary),board)
 board.BuildConnectivity();conn=board.GetConnectivity();conn.RecalculateRatsnest()
 unconnected=conn.GetUnconnectedCount(False)
 fn=f'{index:04d}.svg'
 subprocess.run(['kicad-cli','pcb','export','svg','--layers','F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Silkscreen,Edge.Cuts,F.Fab','--mode-single','--fit-page-to-board','--exclude-drawing-sheet','-o',str(frame_dir/fn),str(temporary)],stdout=exportlog,stderr=exportlog,check=True)
 record={'frame':fn,'t':round(max(0,t-start),3),'phase':phase,'step':step,'placed':placed,'vias':sum(isinstance(x,p.PCB_VIA) for x in board.GetTracks()),'unrouted':unconnected,'reconstructed':reconstructed,'source':source_name}
 log.write(json.dumps(record)+'\n');log.flush()
 index+=1
 if index%20==0:print(json.dumps({'frames':index,'phase':phase,'unrouted':unconnected}),flush=True)
for snap in sorted((root/f'attempts/{label}/placement').glob('*.json')):
 states=json.loads(snap.read_text());refs={s['componentId'] for s in states}
 if not refs:continue
 b=p.LoadBoard(str(boardpath))
 for t in list(b.GetTracks()):b.Delete(t)
 for z in list(b.Zones()):b.Delete(z)
 for f in list(b.GetFootprints()):
  if f.GetReference() not in refs:b.Delete(f)
 for s in states:
  q=placements[s['componentId']]
  assert abs(q['x']-s['center']['x'])<1e-8 and abs(q['y']-s['center']['y'])<1e-8
 emit(b,'place',f'packed {len(refs)} footprints',snap.stat().st_mtime,len(refs),False,str(snap.relative_to(root)))
revealed=set()
for i,net in enumerate(nets):
 revealed.add(net);b=p.LoadBoard(str(boardpath))
 for t in list(b.GetTracks()):
  is_stitch=isinstance(t,p.PCB_VIA) and (t.GetPosition().x,t.GetPosition().y,t.GetNetname()) in stitches
  if t.GetNetname() not in revealed or is_stitch:b.Delete(t)
 for z in list(b.Zones()):b.Delete(z)
 emit(b,'route',f'net reveal: {net}',route_start+(i+1)/len(nets)*route_status['seconds'],78,True,str((source/'route-output-physical.json').relative_to(root)))
visible_layers=set();pour_time=(source/'copper.circuit.json').stat().st_mtime
for layer in [p.In1_Cu,p.B_Cu,p.F_Cu]:
 visible_layers.add(layer);b=p.LoadBoard(str(boardpath))
 for z in list(b.Zones()):
  if z.GetLayer() not in visible_layers:b.Delete(z)
 emit(b,'pour',f'ground pour and stitching: {b.GetLayerName(layer)}',pour_time,78,True,str((source/'copper.circuit.json').relative_to(root)))
log.close();exportlog.close();temporary.unlink(missing_ok=True)
print(json.dumps({'complete':True,'frames':index}),flush=True)
