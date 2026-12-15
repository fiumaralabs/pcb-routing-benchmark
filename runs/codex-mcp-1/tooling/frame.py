import json,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def frame(phase,step,placed=None):
 frames=ROOT/'frames'; n=len(list(frames.glob('*.svg')))
 name=f'{n:04}.svg'
 with (ROOT/'logs/frame-export.log').open('a') as log:
  subprocess.run(['kicad-cli','pcb','export','svg','--layers','F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Silkscreen,Edge.Cuts,F.Fab','--mode-single','--fit-page-to-board','--exclude-drawing-sheet','-o',str(frames/name),str(ROOT/'out/c1.kicad_pcb')],stdout=log,stderr=log,check=True)
  r=subprocess.run(['/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3',str(ROOT/'tooling/metrics.py')],stdout=subprocess.PIPE,stderr=log,check=True,text=True)
 metrics=json.loads(r.stdout)
 entry={'frame':name,'t':time.time(),'phase':phase,'step':step,'placed':metrics['placed'],'vias':metrics['vias'],'unrouted':metrics['unconnected']}
 with (frames/'log.jsonl').open('a') as f:f.write(json.dumps(entry)+'\n')
 return entry
if __name__=='__main__':
 import sys
 print(frame(sys.argv[1],sys.argv[2]))
