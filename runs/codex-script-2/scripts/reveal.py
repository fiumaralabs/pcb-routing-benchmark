import pcbnew as p
import json, time, subprocess, hashlib
from pathlib import Path
board_path=Path('out/c1.kicad_pcb')
before=hashlib.sha256(board_path.read_bytes()).hexdigest()
b=p.LoadBoard(str(board_path))
log=Path('frames/log.jsonl')
raw=log.read_text()
if not Path('frames/log-raw.jsonl').exists():Path('frames/log-raw.jsonl').write_text(raw)
records={r['frame']:r for r in map(json.loads,raw.splitlines())}
log.write_text(''.join(json.dumps(records[k])+'\n' for k in sorted(records)))
frame=max(records)
groups={}
for t in list(b.GetTracks()):
 d={'via':isinstance(t,p.PCB_VIA),'start':(t.GetStart().x,t.GetStart().y),'end':(t.GetEnd().x,t.GetEnd().y),'width':t.GetWidth(p.F_Cu) if isinstance(t,p.PCB_VIA) else t.GetWidth(),'net':t.GetNetCode(),'layer':t.GetLayer(),'locked':t.IsLocked()}
 if d['via']:d.update(drill=t.GetDrillValue(),top=t.TopLayer(),bottom=t.BottomLayer(),kind=t.GetViaType())
 groups.setdefault(t.GetNetname(),[]).append(d)
 b.Delete(t)
for z in b.Zones():z.UnFill()
def save(step,phase):
 global frame
 frame+=1
 b.BuildConnectivity()
 p.SaveBoard('frames/reveal-current.kicad_pcb',b)
 subprocess.run(['kicad-cli','pcb','export','svg','--layers','F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Silkscreen,Edge.Cuts,F.Fab','--mode-single','--fit-page-to-board','--exclude-drawing-sheet','-o',f'frames/{frame:04}.svg','frames/reveal-current.kicad_pcb'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 with log.open('a') as f:f.write(json.dumps({'frame':frame,'t':time.time(),'phase':phase,'step':step,'placed':78,'vias':sum(isinstance(t,p.PCB_VIA) for t in b.GetTracks()),'unrouted':b.GetConnectivity().GetUnconnectedCount(False),'reconstructed':True})+'\n')
def order(name):
 return (0 if any(x in name for x in ['LTE_ANT','GNSS_ANT','HOST_RF','RF_MATCH','BLE_UFL']) else 1 if name in ['VIN','VDD_HOST_1V8','GND'] else 2,name)
save('Final-layout routing reveal: placement only','place')
for name,items in sorted(groups.items(),key=lambda x:order(x[0])):
 for d in items:
  t=p.PCB_VIA(b) if d['via'] else p.PCB_TRACK(b)
  t.SetStart(p.VECTOR2I(*d['start']));t.SetEnd(p.VECTOR2I(*d['end']));t.SetWidth(d['width']);t.SetNetCode(d['net']);t.SetLocked(d['locked'])
  if d['via']:t.SetDrill(d['drill']);t.SetViaType(d['kind']);t.SetLayerPair(d['top'],d['bottom'])
  else:t.SetLayer(d['layer'])
  b.Add(t)
 save('Final routing reveal: '+name,'route')
p.ZONE_FILLER(b).Fill(b.Zones())
save('Final routing reveal: ground and power fills','pour')
assert before==hashlib.sha256(board_path.read_bytes()).hexdigest()
for q in Path('frames').glob('reveal-current.*'):q.unlink()
records=[json.loads(s) for s in log.read_text().splitlines()]
summary={'frames':len(records),'reconstructed_frames':sum(r.get('reconstructed',False) for r in records),'actual_frames':sum(not r.get('reconstructed',False) for r in records),'unique_frame_ids':len({r['frame'] for r in records}),'canonical_sha256':before}
assert 150<=len(records)<=400
assert all(Path(f"frames/{r['frame']:04}.svg").exists() for r in records)
Path('recording.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary),flush=True)
