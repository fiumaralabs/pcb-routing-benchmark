import json,subprocess,sys,os,time,hashlib
from pathlib import Path
label=sys.argv[1];limit=int(sys.argv[2]) if len(sys.argv)>2 else 8
root=Path.cwd();frames=root/'frames';work=frames/'work';work.mkdir(exist_ok=True,parents=True)
py='/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3'
start=Path('PREP_DONE').stat().st_mtime;log=frames/'log.jsonl';index=len(log.read_text().splitlines())
files=sorted(Path(f'attempts/{label}/checkpoints').glob('*.json'),key=lambda p:int(p.stem.split('-')[0]));seen=set();unique=[]
for path in files:
 data=json.loads(path.read_text())
 if not data.get('traces'):continue
 digest=hashlib.sha256(json.dumps(data['traces'],sort_keys=True).encode()).hexdigest()
 if digest in seen:continue
 seen.add(digest);unique.append(path)
if len(unique)>limit:unique=[unique[round(i*(len(unique)-1)/(limit-1))] for i in range(limit)]
layers='F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Silkscreen,Edge.Cuts,F.Fab'
with open('logs/frames-checkpoints.log','a') as stdout,open('logs/frames-checkpoints-stderr.log','a') as stderr:
 for route in unique:
  subprocess.run([py,'scripts/import.py',f'attempts/{label}/placement.json',str(work/'c1.kicad_pcb'),str(route)],check=True,stdout=stdout,stderr=stderr)
  name=f'{index:04d}.svg'
  subprocess.run(['kicad-cli','pcb','export','svg','--layers',layers,'--mode-single','--fit-page-to-board','--exclude-drawing-sheet','-o',str(frames/name),str(work/'c1.kicad_pcb')],check=True,stdout=stdout,stderr=stderr)
  subprocess.run([py,'scripts/frame-stats.py',str(work/'c1.kicad_pcb'),str(work/'stats.json')],check=True,stdout=stdout,stderr=stderr)
  entry={'frame':name,'t':round(time.time()-start,3),'phase':'route','attempt':label,'step':route.stem,**json.loads((work/'stats.json').read_text()),'reconstructed':False,'source_state':'retained native autorouter checkpoint','source_file':str(route)}
  with log.open('a') as f:f.write(json.dumps(entry)+'\n')
  index+=1
print('Native checkpoint frames',len(unique),'total',index)
