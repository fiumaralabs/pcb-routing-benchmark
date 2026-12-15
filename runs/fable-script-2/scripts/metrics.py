# Board numbers for result.json: vias, track length, RF nets, decoupling distances, plane checks.
import pcbnew, sys, os, json, math, statistics, collections, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from shapely.geometry import Polygon
from shapely.ops import unary_union
b = load()
bb = b.GetBoardEdgesBoundingBox()
m = {"board_mm": [round(pcbnew.ToMM(bb.GetWidth()) - 0.1, 2), round(pcbnew.ToMM(bb.GetHeight()) - 0.1, 2)]}   # minus the 0.1 mm outline stroke
m["board_area_mm2"] = round(m["board_mm"][0] * m["board_mm"][1], 1)
fps = list(b.GetFootprints())
m["footprints"] = len(fps); m["footprints_on_bottom"] = sum(1 for f in fps if f.IsFlipped())
tr = [t for t in b.GetTracks() if t.Type() != pcbnew.PCB_VIA_T]; vs = [t for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T]
m["vias"] = len(vs)
pw = {"GND", "VIN", "VDD_HOST_1V8"}
m["vias_gnd_power"] = sum(1 for v in vs if v.GetNetname().split("/")[-1] in pw); m["vias_signal"] = m["vias"] - m["vias_gnd_power"]
m["via_sizes"] = dict(collections.Counter(f"{pcbnew.ToMM(v.GetWidth(pcbnew.F_Cu)):.2f}/{pcbnew.ToMM(v.GetDrill()):.2f}" for v in vs))
m["track_length_mm"] = round(sum(pcbnew.ToMM(t.GetLength()) for t in tr), 1)
m["track_length_by_layer_mm"] = {n: round(sum(pcbnew.ToMM(t.GetLength()) for t in tr if t.GetLayer() == l), 1) for n, l in L.items()}
m["track_segments"] = len(tr); m["min_track_width_mm"] = min(pcbnew.ToMM(t.GetWidth()) for t in tr)
# RF nets
ring = lambda c: [rel(c.CPoint(j)) for j in range(c.PointCount())]
def fillpoly(name, layer):
    z = next(z for z in b.Zones() if z.GetZoneName() == name); ps = z.GetFilledPolysList(layer)
    return unary_union([Polygon(ring(ps.Outline(i)), [ring(ps.Hole(i, h)) for h in range(ps.HoleCount(i))]).buffer(0) for i in range(ps.OutlineCount())])   # buffer(0): KiCad fills are fractured polygons
in1 = fillpoly("GND_REF", pcbnew.In1_Cu); fcu = fillpoly("GND_F", pcbnew.F_Cu)
rf = {}
for nm, n in b.GetNetsByName().items():
    if "RF50" not in n.GetNetClassName(): continue
    ts = [t for t in tr if t.GetNetCode() == n.GetNetCode()]
    g = unary_union([LineString([rel(t.GetStart()), rel(t.GetEnd())]) for t in ts])
    rf[str(nm).split("/")[-1]] = {"length_mm": round(sum(pcbnew.ToMM(t.GetLength()) for t in ts), 2), "vias": sum(1 for v in vs if v.GetNetCode() == n.GetNetCode()),
                   "widths_mm": sorted({round(pcbnew.ToMM(t.GetWidth()), 3) for t in ts}), "layers": sorted({t.GetLayerName() for t in ts}),
                   "in1_gnd_under_trace": bool(in1.contains(g.buffer(0.25))),   # solid In1 GND at least 0.15 mm beyond both trace edges
                   "coplanar_gap_mm": round(fcu.distance(g) - 0.0995, 3)}
m["rf"] = rf
m["rf_total_length_mm"] = round(sum(r["length_mm"] for r in rf.values()), 2); m["rf_vias"] = sum(r["vias"] for r in rf.values())
m["antenna_paths_mm"] = {"LTE U3.35->J1": rf["LTE_ANT"]["length_mm"], "GNSS U10.B9->J10": rf["GNSS_ANT"]["length_mm"],
                         "BLE U5.31->J2 (copper, excl. L4-L6 bodies)": round(sum(rf[k]["length_mm"] for k in ["HOST_RF", "RF_MATCH1", "RF_MATCH2", "BLE_UFL"]), 2)}
# decoupling: cap's supply pad -> nearest IC pad on the same net (centre to centre)
dec = {}
for f in fps:
    if not f.GetReference().startswith("C"): continue
    pads = list(f.Pads()); nets = [p.GetNetname().split("/")[-1] for p in pads]
    if "GND" not in nets: continue
    for p in pads:
        if p.GetNetCode() == 0 or p.GetNetname().split("/")[-1] == "GND": continue   # netless = paste-only sub-pads
        best = None
        for g in fps:
            if not g.GetReference().startswith("U"): continue
            for q in g.Pads():
                if q.GetNetCode() == p.GetNetCode():
                    d = math.dist(rel(p.GetPosition()), rel(q.GetPosition()))
                    if best is None or d < best[0]: best = (round(d, 2), f"{g.GetReference()}.{q.GetNumber()}", p.GetNetname().split("/")[-1])
        if best: dec[f.GetReference()] = best
m["decoupling"] = dict(sorted(dec.items(), key=lambda kv: kv[1][0]))
m["decoupling_median_mm"] = round(statistics.median(v[0] for v in dec.values()), 2); m["decoupling_max_mm"] = max(v[0] for v in dec.values())
m["decoupling_caps"] = len(dec)
m["zones"] = [f"{z.GetZoneName()}:{z.GetNetname()}:{','.join(b.GetLayerName(l) for l in z.GetLayerSet().Seq())}" for z in b.Zones()]
m["signal_tracks_on_planes"] = sum(1 for t in tr if t.GetLayer() in (pcbnew.In1_Cu, pcbnew.In3_Cu, pcbnew.B_Cu))
d = json.load(open(os.path.join(WD, "tmp", "drc.json")))
m["drc"] = {"errors": sum(1 for v in d["violations"] if v["severity"] == "error"), "warnings": sum(1 for v in d["violations"] if v["severity"] == "warning"),
            "unconnected": len(d["unconnected_items"]), "schematic_parity": len(d["schematic_parity"])}
m["wall_clock_min"] = round((time.time() - T0) / 60, 1)
json.dump(m, open(os.path.join(WD, "tmp", "metrics.json"), "w"), indent=1)
print(json.dumps({k: v for k, v in m.items() if k != "decoupling"}, indent=1)); print(m["decoupling"])
