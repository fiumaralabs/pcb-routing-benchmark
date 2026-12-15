# Import the Freerouting session and copy the new signal copper into the real board net by net (reconstructed reveal).
import pcbnew, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from shapely.ops import unary_union
fb = pcbnew.LoadBoard(os.path.join(WD, "tmp", "fr", "c1.kicad_pcb"))
assert pcbnew.ImportSpecctraSES(fb, os.path.join(WD, "tmp", "fr", "c1.ses"))
b = load()
INNER = box(-16.0, -15.0, 16.0, 15.0)   # castellated pad centres sit on the edge: stop tracks 0.5 mm inside it (still inside the pad)
have, hv = {}, set()                    # existing pre-routes: skip what the session merely echoes back
for t in b.GetTracks():
    if t.Type() == pcbnew.PCB_VIA_T:
        x, y = rel(t.GetPosition()); hv.add((t.GetNetname(), round(x, 2), round(y, 2)))
    else:
        have.setdefault((t.GetNetname(), t.GetLayer()), []).append(
            LineString([rel(t.GetStart()), rel(t.GetEnd())]).buffer(pcbnew.ToMM(t.GetWidth()) / 2 + 0.003))
have = {k: unary_union(v) for k, v in have.items()}
bynet = {}
for t in fb.GetTracks():
    bynet.setdefault(t.GetNetname(), []).append(t)
length = lambda ts: sum(pcbnew.ToMM(t.GetLength()) for t in ts if t.Type() != pcbnew.PCB_VIA_T)
nseg = nvia = 0
for nm in sorted(bynet, key=lambda n: length(bynet[n])):
    n = b.FindNet(nm); assert n, nm
    added = 0
    for t in bynet[nm]:
        if t.Type() == pcbnew.PCB_VIA_T:
            x, y = rel(t.GetPosition())
            if (nm, round(x, 2), round(y, 2)) not in hv:
                via(b, n, x, y); nvia += 1; added += 1
            continue
        ls = LineString([rel(t.GetStart()), rel(t.GetEnd())])
        h = have.get((nm, t.GetLayer()))
        if h is not None and h.contains(ls): continue
        c = ls.intersection(INNER)
        if c.is_empty or c.geom_type != "LineString": continue
        s = pcbnew.PCB_TRACK(b); (x0, y0), (x1, y1) = c.coords
        s.SetStart(P(x0, y0)); s.SetEnd(P(x1, y1)); s.SetWidth(max(t.GetWidth(), mm(0.127))); s.SetLayer(t.GetLayer()); s.SetNet(n)   # max(): Freerouting necks down to 0.095 at some pads, below the 0.1 minimum
        b.Add(s); nseg += 1; added += 1
    if added:
        snap(b, "route", f"freerouting: {nm}", extra={"reconstructed": True})
save(b)
b.BuildConnectivity()
print("imported nets", len(bynet), "segments", nseg, "vias", nvia, "unrouted now", b.GetConnectivity().GetUnconnectedCount(False))
