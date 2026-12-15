# Objective metrics: area, vias, track length, RF nets, decoupling distance (cap -> nearest same-net IC power pin).
import sys, os, math, json, statistics
sys.path.insert(0, os.path.dirname(__file__))
from common import *
b = load(sys.argv[1])
T = pcbnew.ToMM
tr = list(b.GetTracks())
vias = [t for t in tr if t.Type() == pcbnew.PCB_VIA_T]
segs = [t for t in tr if t.Type() != pcbnew.PCB_VIA_T]
bb = b.GetBoardEdgesBoundingBox()
RF = ["/Modem and SIM/LTE_ANT", "/Host and flash/HOST_RF", "/Host and flash/RF_MATCH1",
      "/Host and flash/RF_MATCH2", "/Host and flash/BLE_UFL", "/GNSS/GNSS_ANT"]
rf = {}
for n in RF:
    s = [t for t in segs if t.GetNetname() == n]
    rf[n] = {"vias": sum(1 for v in vias if v.GetNetname() == n),
             "length_mm": round(sum(T(t.GetLength()) for t in s), 2),
             "widths_mm": sorted({round(T(t.GetWidth()), 3) for t in s})}
# decoupling: every capacitor with one GND pin; distance from its non-GND pad to the nearest
# power pin of an IC (U*) on the same net
ics = [f for f in b.GetFootprints() if f.GetReference().startswith("U")]
dec = {}
for f in b.GetFootprints():
    r = f.GetReference()
    if not r.startswith("C"): continue
    ps = [p for p in f.Pads() if p.GetNetname()]
    if len(ps) != 2 or "GND" not in [p.GetNetname() for p in ps]: continue
    sp = [p for p in ps if p.GetNetname() != "GND"][0]
    best = None
    for u in ics:
        for q in u.Pads():
            if q.GetNetname() == sp.GetNetname():
                d = T((q.GetPosition() - sp.GetPosition()).EuclideanNorm())
                if best is None or d < best[0]: best = (round(d, 2), u.GetReference() + "." + q.GetNumber())
    if best: dec[r] = {"net": sp.GetNetname(), "to": best[1], "mm": best[0]}
out = {"board_mm": [round(T(bb.GetWidth()), 2), round(T(bb.GetHeight()), 2)],
       "board_area_mm2": round(T(bb.GetWidth()) * T(bb.GetHeight()), 1),
       "vias": len(vias), "track_segments": len(segs),
       "track_length_mm": round(sum(T(t.GetLength()) for t in segs), 1),
       "rf": rf,
       "decoupling_median_mm": round(statistics.median(v["mm"] for v in dec.values()), 2),
       "decoupling": dec}
print(json.dumps(out, indent=1))
