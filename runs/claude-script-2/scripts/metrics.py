import json, statistics, pcbnew
from common import *
b = pcbnew.LoadBoard(OUT)
tr = [t for t in b.GetTracks() if t.GetClass() == "PCB_TRACK"]
vias = [t for t in b.GetTracks() if t.GetClass() == "PCB_VIA"]
gnd = b.FindNet("GND").GetNetCode()
length = sum(t.GetLength() for t in tr) / 1e6
per_layer = {}
for t in tr:
    per_layer[b.GetLayerName(t.GetLayer())] = round(per_layer.get(b.GetLayerName(t.GetLayer()), 0) + t.GetLength() / 1e6, 1)
rf = {}
for t in b.GetTracks():
    if t.GetNetClassName().startswith("RF50"):
        n = t.GetNetname().split("/")[-1]
        r = rf.setdefault(n, {"vias": 0, "length_mm": 0.0, "widths_mm": set(), "layers": set()})
        if t.GetClass() == "PCB_VIA":
            r["vias"] += 1
        else:
            r["length_mm"] += t.GetLength() / 1e6; r["widths_mm"].add(round(t.GetWidth() / 1e6, 3)); r["layers"].add(b.GetLayerName(t.GetLayer()))
for r in rf.values():
    r["length_mm"] = round(r["length_mm"], 2); r["widths_mm"] = sorted(r["widths_mm"]); r["layers"] = sorted(r["layers"])
# decoupling: each C to the nearest IC (U*) pad on the same non-GND net
ics = [f for f in b.GetFootprints() if f.GetReference().startswith("U")]
dec = {}
for f in b.GetFootprints():
    if not f.GetReference().startswith("C"):
        continue
    for p in f.Pads():
        if p.GetNetCode() in (0, gnd):
            continue
        best = None
        for u in ics:
            for q in u.Pads():
                if q.GetNetCode() == p.GetNetCode():
                    d = (q.GetPosition() - p.GetPosition()).EuclideanNorm() / 1e6
                    if best is None or d < best[0]:
                        best = (d, f"{u.GetReference()}.{q.GetNumber()}")
        if best:
            dec[f.GetReference()] = {"net": p.GetNetname().split("/")[-1], "ic_pin": best[1], "mm": round(best[0], 2)}
bb = b.GetBoardEdgesBoundingBox()
out = {
    "board_mm": [round(bb.GetWidth() / 1e6, 2), round(bb.GetHeight() / 1e6, 2)],
    "board_area_mm2": round(bb.GetWidth() / 1e6 * bb.GetHeight() / 1e6, 1),
    "footprints": len(list(b.GetFootprints())),
    "bottom_side_footprints": sum(f.IsFlipped() for f in b.GetFootprints()),
    "track_segments": len(tr), "track_length_mm": round(length, 1), "track_length_by_layer_mm": per_layer,
    "vias_total": len(vias), "vias_signal_power": sum(v.GetNetCode() != gnd for v in vias), "vias_gnd": sum(v.GetNetCode() == gnd for v in vias),
    "rf": rf,
    "decoupling_median_mm": round(statistics.median(d["mm"] for d in dec.values()), 2),
    "decoupling": dec,
    "zones": [(z.GetZoneName(), b.GetLayerName(z.GetLayer())) for z in b.Zones()],
}
print(json.dumps(out, indent=1))
