"""Import a Freerouting session into out/c1.kicad_pcb, keep locked RF copper."""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *
ses = sys.argv[1]
b = pcbnew.LoadBoard(PCB)
rf = [(t.GetStart(), t.GetEnd(), t.GetWidth(), t.GetLayer(), t.GetNetname()) for t in b.GetTracks() if t.IsLocked()]
assert pcbnew.ImportSpecctraSES(b, ses)
have = {(t.GetStart().x, t.GetStart().y, t.GetEnd().x, t.GetEnd().y) for t in b.GetTracks()}
nets = b.GetNetsByName()
for s, e, w, l, n in rf:
    if (s.x, s.y, e.x, e.y) not in have:
        t = pcbnew.PCB_TRACK(b); t.SetStart(s); t.SetEnd(e); t.SetWidth(w); t.SetLayer(l); t.SetNet(nets[n]); b.Add(t)
for t in b.GetTracks():
    if t.GetNetClassName() == 'RF50' or t.GetNetname() in [r[4] for r in rf]: t.SetLocked(True)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
b.BuildConnectivity()
print('tracks', len(b.GetTracks()), 'unconnected', b.GetConnectivity().GetUnconnectedCount(False))
pcbnew.SaveBoard(sys.argv[2] if len(sys.argv) > 2 else PCB, b)
