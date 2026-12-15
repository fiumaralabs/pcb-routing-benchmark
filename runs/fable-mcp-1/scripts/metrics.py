# Read-only metrics for result.json: track length, vias, RF nets, decoupling distance.
# usage: metrics.py board.kicad_pcb out.json
import sys, json, math, statistics, collections, pcbnew
mm = pcbnew.ToMM
b = pcbnew.LoadBoard(sys.argv[1])
RF = ["/Modem and SIM/LTE_ANT", "/GNSS/GNSS_ANT", "/Host and flash/HOST_RF", "/Host and flash/RF_MATCH1",
      "/Host and flash/RF_MATCH2", "/Host and flash/BLE_UFL"]
length = collections.defaultdict(float); nseg = 0; vias = collections.Counter(); vianet = collections.Counter()
rf = {n: {"vias": 0, "length_mm": 0.0, "widths_mm": set(), "layers": set()} for n in RF}
for t in b.GetTracks():
    n = t.GetNetname()
    if t.GetClass() == "PCB_VIA":
        try: w = t.GetWidth(pcbnew.F_Cu)
        except TypeError: w = t.GetWidth()
        vias[f"{mm(w):.2f}/{mm(t.GetDrillValue()):.2f}"] += 1; vianet["GND" if n == "GND" else "power" if n in ("VIN", "VDD_HOST_1V8") else "signal"] += 1
        if n in rf: rf[n]["vias"] += 1
    else:
        nseg += 1; length[t.GetLayerName()] += mm(t.GetLength())
        if n in rf:
            rf[n]["length_mm"] += mm(t.GetLength()); rf[n]["widths_mm"].add(round(mm(t.GetWidth()), 3)); rf[n]["layers"].add(t.GetLayerName())
for v in rf.values():
    v["length_mm"] = round(v["length_mm"], 3); v["widths_mm"] = sorted(v["widths_mm"]); v["layers"] = sorted(v["layers"])
# decoupling: every C with one pad on GND and the other on a net that also reaches an IC (U*) pad;
# distance = cap pad centre -> nearest IC pad centre on that net
icpads = collections.defaultdict(list)
for f in b.GetFootprints():
    if f.GetReference().startswith("U"):
        for p in f.Pads():
            if p.GetNetname(): icpads[p.GetNetname()].append((f.GetReference(), p.GetNumber(), p.GetPosition()))
dec = []
for f in b.GetFootprints():
    r = f.GetReference()
    if not r.startswith("C"): continue
    nets = {p.GetNetname(): p for p in f.Pads() if p.GetNetname()}  # 0201 footprints carry extra netless pads
    if "GND" not in nets or len(nets) != 2: continue
    net, pad = next((n, p) for n, p in nets.items() if n != "GND")
    if net not in icpads: continue
    q = pad.GetPosition()
    d, ic, pin = min((math.hypot(mm(q.x - p.x), mm(q.y - p.y)), u, num) for u, num, p in icpads[net])
    dec.append({"cap": r, "net": net, "ic_pin": f"{ic}.{pin}", "mm": round(d, 3)})
dec.sort(key=lambda e: e["mm"])
pw = [e for e in dec if not any(k in e["net"] for k in ("XL", "XTAL", "ANT", "RF", "RESET"))]
bb = b.GetBoardEdgesBoundingBox()
out = {"track_length_mm": round(sum(length.values()), 2), "track_length_by_layer_mm": {k: round(v, 2) for k, v in sorted(length.items())},
       "segments": nseg, "vias_total": sum(vias.values()), "vias_by_size": dict(vias), "vias_by_kind": dict(vianet),
       "rf": rf, "decoupling_median_mm": round(statistics.median(e["mm"] for e in pw), 3), "decoupling_max_mm": max(e["mm"] for e in pw),
       "decoupling_caps": len(pw), "decoupling": dec,
       "footprints": len(b.GetFootprints()), "footprints_top": sum(1 for f in b.GetFootprints() if not f.IsFlipped()),
       "outline_mm": [round(mm(bb.GetWidth()), 2), round(mm(bb.GetHeight()), 2)], "zones": len(b.Zones()),
       "unrouted": b.GetConnectivity().GetUnconnectedCount(True),
       "models": {r: [m.m_Filename for m in b.FindFootprintByReference(r).Models()] for r in ("J1", "J2", "J10")}}
json.dump(out, open(sys.argv[2], "w"), indent=1)
print(json.dumps({k: v for k, v in out.items() if k != "decoupling"}))
for e in dec: print(e["cap"], e["net"], e["ic_pin"], e["mm"])
