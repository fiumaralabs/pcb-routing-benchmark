import json,subprocess,sys,time
from pathlib import Path
root=Path.cwd();label=sys.argv[1];work=root/'frames/work';frames=root/'frames';py='/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3'
log=frames/'log.jsonl';index=len(log.read_text().splitlines());start=Path('PREP_DONE').stat().st_mtime;pours=json.load(open(f'attempts/{label}/pours.json'))
layers='F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Silkscreen,Edge.Cuts,F.Fab'
with open('logs/frames-stdout.log','a') as stdout,open('logs/frames-stderr.log','a') as stderr:
 for count in range(1,len(pours)+1):
  p=work/f'pour-{count}.json';p.write_text(json.dumps(pours[:count]));board=work/'c1.kicad_pcb'
  subprocess.run([py,'scripts/import-pours.py',f'attempts/{label}/eval/tracks.kicad_pcb',str(p),str(board)],check=True,stdout=stdout,stderr=stderr)
  name=f'{index:04d}.svg'
  subprocess.run(['kicad-cli','pcb','export','svg','--layers',layers,'--mode-single','--fit-page-to-board','--exclude-drawing-sheet','-o',str(frames/name),str(board)],check=True,stdout=stdout,stderr=stderr)
  subprocess.run([py,'scripts/frame-stats.py',str(board),str(work/'stats.json')],check=True,stdout=stdout,stderr=stderr)
  stats=json.load(open(work/'stats.json'))
  with log.open('a') as f:f.write(json.dumps({'frame':name,'t':round(time.time()-start,3),'phase':'pour','attempt':label,'step':count,**stats,'reconstructed':True,'source_state':'native tscircuit pour polygons revealed by layer'})+'\n')
  index+=1
print('frames done',index)
