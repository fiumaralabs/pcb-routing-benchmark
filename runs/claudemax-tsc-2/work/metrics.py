"""Placement/routing metrics for a KiCad board (read-only).
usage: metrics.py board.kicad_pcb [json_out]"""
import json, math, statistics, sys
import pcbnew

b = pcbnew.LoadBoard(sys.argv[1])
mm = pcbnew.ToMM
pads = {}  # (ref, num) -> [pads]
bynet = {}
for fp in b.GetFootprints():
    for p in fp.Pads():
        if not len(p.GetLayerSet().CuStack()):
            continue
        pads.setdefault((fp.GetReference(), p.GetNumber()), []).append(p)
        bynet.setdefault(p.GetNetname(), []).append(p)


def pos(p):
    return mm(p.GetPosition().x), mm(p.GetPosition().y)


def dist(a, b):
    (ax, ay), (bx, by) = pos(a), pos(b)
    return math.hypot(ax - bx, ay - by)


# decoupling: each cap -> nearest IC pad on its non-GND net
ICS = ("U1", "U3", "U5", "U8", "U10")
decap = {}
for fp in b.GetFootprints():
    ref = fp.GetReference()
    if not ref.startswith("C"):
        continue
    for p in fp.Pads():
        net = p.GetNetname()
        if net in ("GND", "") or not net:
            continue
        ic = [q for q in bynet.get(net, []) if q.GetParentFootprint().GetReference() in ICS]
        if ic:
            q = min(ic, key=lambda q: dist(p, q))
            decap[ref] = (round(dist(p, q), 2), q.GetParentFootprint().GetReference() + "." + q.GetNumber(), net)

# MST ratsnest length over non-GND nets
def mst(ps):
    pts = [pos(p) for p in ps]
    if len(pts) < 2:
        return 0.0
    seen, tot = {0}, 0.0
    best = {i: math.hypot(pts[0][0] - pts[i][0], pts[0][1] - pts[i][1]) for i in range(1, len(pts))}
    while best:
        i = min(best, key=best.get)
        tot += best.pop(i)
        for j in best:
            best[j] = min(best[j], math.hypot(pts[i][0] - pts[j][0], pts[i][1] - pts[j][1]))
    return tot

rats = sum(mst(ps) for n, ps in bynet.items() if n and n != "GND" and not n.startswith("unconnected"))

rf = {}
for name, a, c in (("LTE J1.1-U3.35", ("J1", "1"), ("U3", "35")), ("GNSS J10.1-U10.B9", ("J10", "1"), ("U10", "B9")),
                   ("BLE U5.31-L4.1", ("U5", "31"), ("L4", "1")), ("BLE J2.1-L6.2", ("J2", "1"), ("L6", "2"))):
    rf[name] = round(dist(pads[a][0], pads[c][0]), 2)

# copper stats
tracks = [t for t in b.GetTracks() if t.Type() == pcbnew.PCB_TRACE_T]
vias = [t for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T]
rf_nets = [n for n, nc in ((n.GetNetname(), n.GetNetClassName()) for n in b.GetNetsByNetcode().values()) if "RF50" in nc]
rf_copper = {n: {"len": round(sum(mm(t.GetLength()) for t in tracks if t.GetNetname() == n), 2),
                 "vias": sum(1 for v in vias if v.GetNetname() == n),
                 "widths": sorted({round(mm(t.GetWidth()), 3) for t in tracks if t.GetNetname() == n})} for n in rf_nets}
b.BuildConnectivity()
out = {
    "decap_median_mm": round(statistics.median(v[0] for v in decap.values()), 2),
    "decap": decap,
    "ratsnest_mst_mm": round(rats, 1),
    "rf_pad_distance_mm": rf,
    "tracks": len(tracks), "track_len_mm": round(sum(mm(t.GetLength()) for t in tracks), 1),
    "vias": len(vias),
    "unconnected": b.GetConnectivity().GetUnconnectedCount(False),
    "rf_copper": rf_copper,
}
print(json.dumps({k: v for k, v in out.items() if k != "decap"}, indent=1))
if len(sys.argv) > 2:
    json.dump(out, open(sys.argv[2], "w"), indent=1)
