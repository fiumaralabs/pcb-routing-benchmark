import json,subprocess,sys,os,time,math
from pathlib import Path
root=Path.cwd();py='/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3'
label=sys.argv[1];phase=sys.argv[2];frames=root/'frames';work=frames/'work';work.mkdir(exist_ok=True,parents=True);start=Path('PREP_DONE').stat().st_mtime
log=frames/'log.jsonl';index=len(log.read_text().splitlines()) if log.exists() else 0
layers='F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Silkscreen,Edge.Cuts,F.Fab'
if phase=='place':
 snapshots=sorted(Path(f'attempts/{label}').glob('placement-*.json'),key=lambda p:int(p.stem.split('-')[-1]));steps=[(p,None,int(p.stem.split('-')[-1])) for p in snapshots]
elif phase=='route':
 route=Path(sys.argv[3]);data=json.loads(route.read_text());n=len(data['traces']);steps=[]
 for count in sorted(set([0]+[math.ceil(n*i/int(os.environ.get('ROUTE_STEPS','160'))) for i in range(1,int(os.environ.get('ROUTE_STEPS','160'))+1)])):
  sub={**data,'traces':data['traces'][:count]};path=work/f'route-{count}.json';path.write_text(json.dumps(sub));steps.append((Path(f'attempts/{label}/placement.json'),path,count))
else:raise ValueError(phase)
with open('logs/frames-stdout.log','a') as stdout,open('logs/frames-stderr.log','a') as stderr:
 for placement,route,step in steps:
  cmd=[py,'scripts/import.py',str(placement),str(work/'c1.kicad_pcb')]+([str(route)] if route else [])
  subprocess.run(cmd,check=True,stdout=stdout,stderr=stderr,env={**os.environ,'FRAME_META':str(work/'stats.json')})
  filename=f'{index:04d}.svg'
  subprocess.run(['kicad-cli','pcb','export','svg','--layers',layers,'--mode-single','--fit-page-to-board','--exclude-drawing-sheet','-o',str(frames/filename),str(work/'c1.kicad_pcb')],check=True,stdout=stdout,stderr=stderr)
  subprocess.run([py,'scripts/frame-stats.py',str(work/'c1.kicad_pcb'),str(work/'stats.json')],check=True,stdout=stdout,stderr=stderr)
  stats=json.loads((work/'stats.json').read_text());entry={'frame':filename,'t':round(time.time()-start,3),'phase':phase,'attempt':label,'step':step,**stats,'reconstructed':True,'source_state':'actual packing snapshot' if phase=='place' else 'final autorouter copper revealed in trace order'}
  with log.open('a') as f:f.write(json.dumps(entry)+'\n')
  index+=1
  if index%20==0:print('saved frames',index,flush=True)
print('frames done',index)
