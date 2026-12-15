from common import *
import math
final=p.LoadBoard(str(ROOT/'out/c1.kicad_pcb'));base=p.LoadBoard(str(ROOT/'checkpoints/router-base.kicad_pcb'))
def key(t):
 if isinstance(t,p.PCB_VIA):return ('v',t.GetNetname(),round(p.ToMM(t.GetPosition().x),3),round(p.ToMM(t.GetPosition().y),3))
 return ('t',t.GetNetname(),t.GetLayer(),tuple(round(z,3) for z in xy(t.GetStart())),tuple(round(z,3) for z in xy(t.GetEnd())),round(p.ToMM(t.GetWidth()),3))
keys={key(t) for t in base.GetTracks()};add=[]
for t in list(final.GetTracks()):
 if key(t) not in keys:add.append(t.Duplicate());final.Delete(t)
add.sort(key=lambda t:(t.GetNetname(),not isinstance(t,p.PCB_VIA)))
steps=min(24,max(1,394-sum(1 for _ in open(ROOT/'frames/log.jsonl'))));size=math.ceil(len(add)/steps)
for i in range(0,len(add),size):
 for t in add[i:i+size]:final.Add(t)
 p.ZONE_FILLER(final).Fill(final.Zones())
 frame(final,'route',f'Autorouter result reveal {i//size+1}/{steps}',reconstructed=True)
# Restore the canonical final board, including its original item UUIDs.
b=p.LoadBoard(str(ROOT/'checkpoints/final.kicad_pcb'));save(b)
