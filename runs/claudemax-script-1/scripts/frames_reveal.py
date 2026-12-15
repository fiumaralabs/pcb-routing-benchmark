# Reconstructed reveal of the Freerouting result: start from the pre-routed board and add the
# autorouted copper one net per frame (Freerouting returns only its final session).
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from common import *
pre, routed = sys.argv[1], sys.argv[2]
T = pcbnew.ToMM

def key(t):
    if t.Type() == pcbnew.PCB_VIA_T:
        return ("V", t.GetNetname(), t.GetPosition().x, t.GetPosition().y)
    return ("T", t.GetNetname(), t.GetLayer(), t.GetStart().x, t.GetStart().y, t.GetEnd().x, t.GetEnd().y)

rb = load(routed)
items = []
for t in rb.GetTracks():
    if t.Type() == pcbnew.PCB_VIA_T:
        items.append(("V", t.GetNetname(), t.GetPosition().x, t.GetPosition().y, t.GetWidth(pcbnew.F_Cu), t.GetDrill()))
    else:
        items.append(("T", t.GetNetname(), t.GetLayer(), t.GetStart().x, t.GetStart().y, t.GetEnd().x, t.GetEnd().y, t.GetWidth()))
b = load(pre)
have = {key(t) for t in b.GetTracks()}
new = [it for it in items if (it[:4] if it[0] == "V" else it[:7]) not in have]
bynet = {}
for it in new:
    bynet.setdefault(it[1], []).append(it)
# power first, then by copper length (short local nets before long buses), GND last
def length(n):
    return sum(((it[5] - it[3]) ** 2 + (it[6] - it[4]) ** 2) ** 0.5 for it in bynet[n] if it[0] == "T")
order = sorted(bynet, key=lambda n: (n == "GND", n not in ("VIN", "VDD_HOST_1V8"), length(n)))
CH = 5   # items per frame
for n in order:
    its = bynet[n]
    for c0 in range(0, len(its), CH):
        for it in its[c0:c0 + CH]:
            if it[0] == "V":
                v = pcbnew.PCB_VIA(b); v.SetViaType(pcbnew.VIATYPE_THROUGH)
                v.SetPosition(pcbnew.VECTOR2I(it[2], it[3])); v.SetWidth(it[4])
                v.SetDrill(it[5] if it[5] > 0 else mm(0.15))
                v.SetNet(b.FindNet(n)); b.Add(v)
            else:
                t = pcbnew.PCB_TRACK(b); t.SetLayer(it[2])
                t.SetStart(pcbnew.VECTOR2I(it[3], it[4])); t.SetEnd(pcbnew.VECTOR2I(it[5], it[6]))
                t.SetWidth(it[7]); t.SetNet(b.FindNet(n)); b.Add(t)
        frame(b, "route", "autoroute: " + n.split("/")[-1], reconstructed=True)
print(len(order), "nets revealed,", len(new), "items")
