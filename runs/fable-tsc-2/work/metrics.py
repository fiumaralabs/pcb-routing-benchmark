"""Board metrics from the KiCad board + DRC report. usage: metrics.py board.kicad_pcb drc.json pinmap.json [out.json]"""
import collections, json, math, statistics, sys
import pcbnew

TO = pcbnew.ToMM
b = pcbnew.LoadBoard(sys.argv[1])
drc = json.load(open(sys.argv[2]))
pm = json.load(open(sys.argv[3]))
viol = collections.Counter((v["severity"], v["type"]) for v in drc.get("violations", []))
m = {
    "unconnected": len(drc.get("unconnected_items", [])),
    "drc_errors": sum(n for (s, _), n in viol.items() if s == "error"),
    "drc_warnings": sum(n for (s, _), n in viol.items() if s == "warning"),
    "parity": len(drc.get("schematic_parity", [])),
    "violations": {f"{s}:{t}": n for (s, t), n in sorted(viol.items())},
}
tracks = [t for t in b.GetTracks() if t.Type() != pcbnew.PCB_VIA_T]
vias = [t for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T]
m["vias"] = len(vias)
m["track_length_mm"] = round(sum(TO(t.GetLength()) for t in tracks), 1)
m["segments"] = len(tracks)
bb = b.GetBoardEdgesBoundingBox()
m["board_mm"] = [round(TO(bb.GetWidth()) - 0.05, 2), round(TO(bb.GetHeight()) - 0.05, 2)]
m["board_area_mm2"] = round(m["board_mm"][0] * m["board_mm"][1], 1)
rf = {}
for net in pm["rf"]:
    ts = [t for t in tracks if t.GetNetname() == net]
    rf[net] = {
        "vias": sum(1 for v in vias if v.GetNetname() == net),
        "length_mm": round(sum(TO(t.GetLength()) for t in ts), 2),
        "widths_mm": sorted({round(TO(t.GetWidth()), 3) for t in ts}),
        "layers": sorted({b.GetLayerName(t.GetLayer()) for t in ts}),
    }
m["rf"] = rf
m["rf_total_length_mm"] = round(sum(r["length_mm"] for r in rf.values()), 2)
m["rf_total_vias"] = sum(r["vias"] for r in rf.values())
fps = {f.GetReference(): f for f in b.GetFootprints()}
pad = lambda ref, num: next(p for p in fps[ref].Pads() if p.GetNumber() == num)
dec = {}
for cap, target in pm["decouple"].items():
    if not cap.startswith("C"):
        continue
    ref, num = target.split(".")
    tp = pad(ref, num)
    cp = next(p for p in fps[cap].Pads() if p.GetNetname() == tp.GetNetname())
    dec[cap] = round(TO(int(math.hypot(cp.GetPosition().x - tp.GetPosition().x, cp.GetPosition().y - tp.GetPosition().y))), 2)
m["decoupling_mm"] = dec
m["decoupling_median_mm"] = round(statistics.median(dec.values()), 2)
m["decoupling_max_mm"] = max(dec.values())
if len(sys.argv) > 4:
    json.dump(m, open(sys.argv[4], "w"), indent=1)
print(json.dumps({k: v for k, v in m.items() if k not in ("decoupling_mm", "rf")}))
print("rf", json.dumps({k.split("/")[-1]: [v["vias"], v["length_mm"], v["widths_mm"], v["layers"]] for k, v in rf.items()}))
print("dec", json.dumps(dec))
