from board import *
from pathlib import Path
firsttime=float(open('scripts/data/start.time').read())
def capture(phase,step,placed=78,reconstructed=False,build=True):
 log=Path('frames/log.jsonl')
 num=len(log.read_text().splitlines())+1 if log.exists() else 1
 dest='frames/%04d.svg'%num
 if build:
  b.BuildConnectivity()
  save()
 v=sum(isinstance(t,k.PCB_VIA) for t in b.GetTracks())
 n=b.GetConnectivity().GetUnconnectedCount(False)
 record=dict(frame=num,t=round(time.time()-firsttime,3),phase=phase,step=step,placed=placed,vias=v,unrouted=n)
 if reconstructed:record['reconstructed']=True
 with open('logs/frames.log','a') as fd:
  subprocess.run(['kicad-cli','pcb','export','svg','--layers','F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Silkscreen,Edge.Cuts,F.Fab','--mode-single','--fit-page-to-board','--exclude-drawing-sheet','-o',dest,boardpath],check=True,stdout=fd,stderr=fd)
 print(num,phase,step,placed,v,n,flush=True)
 with open(log,'a') as stream:stream.write(json.dumps(record)+'\n')
def start():
 drawoutline()
 for f in F.values():
  f.Reference().SetVisible(False)
  f.Move(size(200,200))
 count=0
 for label,group in groups:
  for item in group:
   place(item)
   count+=1
  capture('place',label,count)
if __name__=='__main__':start()
