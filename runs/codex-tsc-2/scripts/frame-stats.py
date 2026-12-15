import pcbnew,json,sys
from pathlib import Path
b=pcbnew.LoadBoard(sys.argv[1]);b.BuildConnectivity();b.GetConnectivity().RecalculateRatsnest()
Path(sys.argv[2]).write_text(json.dumps({'placed':len(list(b.GetFootprints())),'vias':sum(isinstance(t,pcbnew.PCB_VIA) for t in b.GetTracks()),'unrouted':b.GetConnectivity().GetUnconnectedCount(False)}))
