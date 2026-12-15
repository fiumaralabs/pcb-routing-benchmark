"""Reconstruct the successful solve from saved automatic placement and trace outputs."""
import os,json,sys,time,datetime,shutil,subprocess
from pathlib import Path
import pcbnew as k
from convert import Import,LAYER
start=datetime.datetime(2026,12,14,9,44,tzinfo=datetime.timezone.utc).timestamp()
dest=Path('frames')
dest.mkdir(exist_ok=True)
tmp=Path('tmp/reveal')
tmp.mkdir(exist_ok=True)
shutil.copyfile('out/c1.kicad_pro',tmp/'c1.kicad_pro')
board=tmp/'c1.kicad_pcb'
actual=Path('out/c1.kicad_pcb')
pcb=json.loads(Path('tscircuit.json').read_text())
adapter=Import(pcb)
np,nt,nz=len(pcb['components']),len(pcb['traces']),len(pcb['regions'])
def sequence():
    for k0,comp in enumerate(pcb['components'],1):
        yield 'place',k0,k0,0,0,comp['ref']
    for k0,trace in enumerate(pcb['traces'],1):
        yield 'route',k0,np,k0,0,trace['connection_name']
    for k0,region in enumerate(pcb['regions'],1):
        yield 'pour',k0,np,nt,k0,LAYER[region['layer']]+' '+region['connectivityKey']
def inspect(path):
    b=k.LoadBoard(str(path))
    b.BuildConnectivity()
    return len(b.GetFootprints()),sum(t.Type()==k.PCB_VIA_T for t in b.GetTracks()),b.GetConnectivity().GetUnconnectedCount(False)
def perform(first=1,last=np+nt+nz):
  log=dest/'log.jsonl'
  if first>1:
     records=log.read_text().splitlines()[:first-1]
     assert len(records)==first-1
     log.write_text('\n'.join(records)+'\n')
  with log.open('w' if first==1 else 'a') as f,open('logs/reveal.log','a') as out:
    for frame,(phase,step,placed,routed,poured,label) in enumerate(sequence(),1):
       if frame<first or frame>last:continue
       svg=dest/f'{frame:04d}.svg'
       if poured==nz:
          path=actual
       else:
          path=board
          adapter.emit(path,placed,routed,poured)
          if poured:
             subprocess.run(['kicad-cli','pcb','drc','--refill-zones','--save-board','--format','json','-o',tmp/'check.json',path],stdout=out,stderr=out,check=True)
       n,v,u=inspect(path)
       assert placed==n
       predicted=sum(q['route_type']=='via' for t in pcb['traces'][:routed] for q in t['route'])
       assert v==predicted,(frame,v,predicted)
       subprocess.run(['code/plot',path,svg],stdout=out,stderr=out,check=True)
       assert svg.stat().st_size>10000
       event=dict(frame=frame,t=round(time.time()-start,3),phase=phase,step=step,placed=n,vias=v,unrouted=u,reconstructed=True,subject=label,file=svg.name)
       f.write(json.dumps(event,separators=(',',':'))+'\n')
       f.flush()
       if frame%25==0 or frame in [first,last,np,np+nt] or phase=='pour':
          print(frame,phase,label,'placed',n,'vias',v,'open',u,'t',event['t'],flush=True)
if __name__=='__main__':perform(*map(int,sys.argv[1:]))
