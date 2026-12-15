import os,json,time,subprocess
from pathlib import Path
import build as B
from layout import *
framedir=Path('frames')
logfile=framedir/'log.jsonl'
n=len(logfile.read_text().splitlines()) if logfile.exists() else 0
layers='F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Silkscreen,Edge.Cuts,F.Fab'
def snap(label,phase,placed=78,run_drc=False,existing=False,**attrs):
    global n
    n+=1
    dest=framedir/f'{n:04}.svg'
    if not existing:B.save()
    if run_drc:
        subprocess.run(['kicad-cli','pcb','drc','--severity-all','--schematic-parity','--refill-zones','--save-board','--format','json','-o','work/frame-drc.json',str(B.out)],check=True,stdout=subprocess.DEVNULL)
        unr=len(json.load(open('work/frame-drc.json'))['unconnected_items'])
    else:unr=B.unconnected()
    subprocess.run(['kicad-cli','pcb','export','svg','--layers',layers,'--mode-single','--fit-page-to-board','--exclude-drawing-sheet','-o',str(dest),str(B.out)],check=True,stdout=subprocess.DEVNULL)
    assert dest.stat().st_size>1000
    nv=sum(isinstance(t,B.k.PCB_VIA) for t in B.b.GetTracks())
    row=dict(frame=n,t=round(time.time()-B.start,3),phase=phase,step=label,placed=placed,vias=nv,unrouted=unr,**attrs)
    with logfile.open('a') as log:print(json.dumps(row),file=log)
    print(n,phase,label,placed,nv,unr,flush=True)
def placeframes():
    B.load()
    B.edge()
    count=0
    for name,refs in groups:
        for r in refs:B.position(r)
        count+=len(refs)
        snap(name,'place',count)
if __name__=='__main__':placeframes()
