import os,subprocess,sys,time,json
from pathlib import Path
import pcbnew as k
here=Path('frames'); log=here/'log.jsonl'
idx=len(log.read_text().splitlines())+1 if log.exists() else 1
path='out/c1.kicad_pcb'
b=k.LoadBoard(path)
via=sum(1 for t in b.GetTracks() if t.GetClass()=='PCB_VIA')
placed=sum(100<=f.GetPosition().x*1e-6<=133 and 90<=f.GetPosition().y*1e-6<=121 for f in b.GetFootprints())
un=b.GetConnectivity().GetUnconnectedCount(False)
dest=here/('%04d.svg'%idx)
with open('logs/frame.log','a') as out:
 subprocess.run(['kicad-cli','pcb','export','svg','--layers','F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Silkscreen,Edge.Cuts,F.Fab','--mode-single','--fit-page-to-board','--exclude-drawing-sheet','-o',str(dest),path],check=True,stdout=out,stderr=out)
assert dest.stat().st_size>100
row=dict(frame=idx,t=round(time.time()-1797159907,2),phase=sys.argv[1],step=' '.join(sys.argv[2:]),placed=placed,vias=via,unrouted=un)
with log.open('a') as out:print(json.dumps(row),file=out)
print(idx,placed,via,un,row['step'])
