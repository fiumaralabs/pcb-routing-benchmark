from common import *
import sys
b=p.LoadBoard(str(ROOT/(sys.argv[2] if len(sys.argv)>2 else 'checkpoints/router-base.kicad_pcb')))
original=[t.Duplicate() for t in b.GetTracks()]
assert p.ImportSpecctraSES(b,str(ROOT/(sys.argv[1] if len(sys.argv)>1 else 'checkpoints/routed.ses')))
def key(t):
 if isinstance(t,p.PCB_VIA):return ('via',t.GetNetname(),t.GetPosition().x,t.GetPosition().y)
 return ('track',t.GetNetname(),t.GetLayer(),t.GetStart().x,t.GetStart().y,t.GetEnd().x,t.GetEnd().y,t.GetWidth())
seen={key(t) for t in b.GetTracks()}
for t in original:
 if key(t) not in seen:b.Add(t);seen.add(key(t))
p.ZONE_FILLER(b).Fill(b.Zones())
save(b,'checkpoints/routed.kicad_pcb')
frame(b,'route','Freerouting result imported and copper refilled')
print('tracks',len(list(b.GetTracks())))
