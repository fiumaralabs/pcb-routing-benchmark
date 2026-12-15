import pcbnew,json
from pathlib import Path
b=pcbnew.LoadBoard(str(Path(__file__).resolve().parents[1]/'out/c1.kicad_pcb'))
b.BuildConnectivity()
ts=list(b.GetTracks())
print(json.dumps({'footprints':len(list(b.GetFootprints())),'placed':sum(0<=pcbnew.ToMM(f.GetPosition().x)<=33 and 0<=pcbnew.ToMM(f.GetPosition().y)<=31 for f in b.GetFootprints()),'vias':sum(isinstance(t,pcbnew.PCB_VIA) for t in ts),'segments':sum(not isinstance(t,pcbnew.PCB_VIA) for t in ts),'unconnected':b.GetConnectivity().GetUnconnectedCount(False),'length_mm':sum(pcbnew.ToMM(t.GetLength()) for t in ts if not isinstance(t,pcbnew.PCB_VIA)),'zones':b.GetAreaCount(),'bottom_footprints':sum(f.IsFlipped() for f in b.GetFootprints())}))
