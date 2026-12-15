from common import *
b=p.LoadBoard(str(ROOT/'checkpoints/preopt.kicad_pcb'))
targets={('/Host and flash/RF_MATCH1',(25.3,13.67),(25.3,13.2)),('/Host and flash/BLE_UFL',(23.58,11.8),(23.03,11.25))}
removed=[]
for t in list(b.GetTracks()):
 if isinstance(t,p.PCB_VIA):continue
 a=tuple(round(x,5) for x in xy(t.GetStart()));c=tuple(round(x,5) for x in xy(t.GetEnd()))
 if (t.GetNetname(),a,c) in targets or (t.GetNetname(),c,a) in targets:
  removed.append((t.GetNetname(),a,c));b.Delete(t)
 elif t.GetNetname()=='VDD_HOST_1V8' and {a,c}=={(10.25,24.7),(10.25,26.9)} and p.ToMM(t.GetWidth())<.2:
  t.SetStart(v(10.25,24.7));t.SetEnd(v(10.25,24.775));removed.append(('VDD shortened',a,c))
assert len(removed)==3,removed
p.ZONE_FILLER(b).Fill(b.Zones())
save(b,'checkpoints/final.kicad_pcb');frame(b,'pour','Final copper cleanup and zone refill')
print(removed)
