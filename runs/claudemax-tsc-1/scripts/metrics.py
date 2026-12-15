"""Board metrics: RF net length/vias/width, total track length, vias, decoupling distances."""
import json, sys, math, collections
import pcbnew
b = pcbnew.LoadBoard(sys.argv[1])
mm = pcbnew.ToMM
RF = ["/Modem and SIM/LTE_ANT", "/GNSS/GNSS_ANT", "/Host and flash/HOST_RF", "/Host and flash/RF_MATCH1", "/Host and flash/RF_MATCH2", "/Host and flash/BLE_UFL"]
tl = collections.defaultdict(float); vias = collections.Counter(); widths = collections.defaultdict(set); layers = collections.defaultdict(set)
total = 0.0; nvia = 0
for t in b.GetTracks():
    n = t.GetNetname()
    if t.GetClass() == "PCB_VIA":
        vias[n] += 1; nvia += 1
    else:
        L = mm(t.GetLength()); tl[n] += L; total += L
        widths[n].add(round(mm(t.GetWidth()), 3)); layers[n].add(b.GetLayerName(t.GetLayer()))
out = {"track_length_mm": round(total, 1), "vias": nvia,
       "rf": {n.split("/")[-1]: {"length_mm": round(tl[n], 2), "vias": vias[n], "widths": sorted(widths[n]), "layers": sorted(layers[n])} for n in RF}}
# decoupling: each capacitor -> nearest pad of an IC (U*) on the cap's non-GND net
pads_by_net = collections.defaultdict(list)
for fp in b.GetFootprints():
    for p in fp.Pads():
        pads_by_net[p.GetNetname()].append((fp.GetReference(), p))
dec = {}
for fp in b.GetFootprints():
    r = fp.GetReference()
    if not r.startswith("C"): continue
    nets = {p.GetNetname() for p in fp.Pads() if p.GetNetname()}
    if "GND" not in nets: continue
    best = None
    for p in fp.Pads():
        n = p.GetNetname()
        if n in ("GND", ""): continue
        for ref2, q in pads_by_net[n]:
            if not ref2.startswith("U"): continue
            d = mm((p.GetPosition() - q.GetPosition()).EuclideanNorm())
            if best is None or d < best[0]: best = (d, ref2, n.split("/")[-1])
    if best: dec[r] = (round(best[0], 2), best[1], best[2])
ds = sorted(v[0] for v in dec.values())
out["decoupling_median_mm"] = ds[len(ds) // 2] if ds else None
out["decoupling"] = dec
print(json.dumps(out, indent=None if len(sys.argv) < 3 else 1))
