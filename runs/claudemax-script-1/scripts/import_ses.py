# Import a Freerouting session onto the pre-routed board.
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from common import *
b = load(sys.argv[1])
assert pcbnew.ImportSpecctraSES(b, sys.argv[2])
save(b, sys.argv[3])
b.BuildConnectivity()
tr = list(b.GetTracks())
print("tracks", sum(t.Type() != pcbnew.PCB_VIA_T for t in tr), "vias", sum(t.Type() == pcbnew.PCB_VIA_T for t in tr),
      "unrouted", b.GetConnectivity().GetUnconnectedCount(True))
