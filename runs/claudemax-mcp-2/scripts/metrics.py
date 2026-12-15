# read-only metrics for result.json
import pcbnew, json, math, statistics, sys
b = pcbnew.LoadBoard(sys.argv[1]); MM = 1e6
tr = list(b.GetTracks())
vias = [t for t in tr if t.Type() == pcbnew.PCB_VIA_T]
segs = [t for t in tr if t.Type() != pcbnew.PCB_VIA_T]
perlayer = {}
for t in segs: perlayer[b.GetLayerName(t.GetLayer())] = perlayer.get(b.GetLayerName(t.GetLayer()), 0) + t.GetLength() / MM
bb = b.GetBoardEdgesBoundingBox()
rf = {}
for n in ["/Modem and SIM/LTE_ANT", "/GNSS/GNSS_ANT", "/Host and flash/HOST_RF", "/Host and flash/RF_MATCH1", "/Host and flash/RF_MATCH2", "/Host and flash/BLE_UFL"]:
    ss = [t for t in segs if t.GetNetname() == n]
    rf[n] = dict(vias=sum(1 for v in vias if v.GetNetname() == n), length_mm=round(sum(t.GetLength() for t in ss) / MM, 3),
                 width_mm=sorted({round(t.GetWidth() / MM, 3) for t in ss}), layers=sorted({b.GetLayerName(t.GetLayer()) for t in ss}))
caps = {"C1": "U3", "C2": "U3", "C3": "U3", "C4": "U3", "C5": "U3", "C6": "U3", "C7": "U3", "C22": "U3", "C26": "U3",
        "C8": "U1", "C9": "U1", "C30": "U5", "C31": "U5", "C32": "U5", "C33": "U5", "C34": "U5", "C35": "U5", "C36": "U5",
        "C37": "U5", "C39": "U5", "C43": "U8", "C80": "U10", "C81": "U10"}
dec = {}
for c, ic in caps.items():
    cf = b.FindFootprintByReference(c); icf = b.FindFootprintByReference(ic)
    best = None
    for p in cf.Pads():
        if not p.GetNumber() or p.GetNetname() == "GND": continue
        for q in icf.Pads():
            if q.GetNetname() == p.GetNetname():
                d = math.hypot((p.GetPosition().x - q.GetPosition().x) / MM, (p.GetPosition().y - q.GetPosition().y) / MM)
                if best is None or d < best[0]: best = (d, "%s.%s" % (ic, q.GetNumber()), p.GetNetname())
    dec[c] = dict(to=best[1], net=best[2], mm=round(best[0], 2))
fps = list(b.GetFootprints())
res = dict(board_w_mm=round(bb.GetWidth() / MM, 3), board_h_mm=round(bb.GetHeight() / MM, 3),
           board_area_mm2=round(bb.GetWidth() * bb.GetHeight() / MM / MM, 1), footprints=len(fps),
           top_side=sum(1 for f in fps if not f.IsFlipped()), bottom_side=sum(1 for f in fps if f.IsFlipped()),
           vias=len(vias), via_sizes=sorted({"%.2f/%.2f" % (v.GetWidth(pcbnew.F_Cu) / MM, v.GetDrillValue() / MM) for v in vias}),
           track_segments=len(segs), track_length_mm=round(sum(perlayer.values()), 1), track_length_per_layer_mm={k: round(v, 1) for k, v in sorted(perlayer.items())},
           zones=[dict(net=z.GetNetname(), layer=b.GetLayerName(z.GetFirstLayer())) for z in b.Zones()],
           rf=rf, decoupling=dec, decoupling_median_mm=round(statistics.median(d["mm"] for d in dec.values()), 2))
print(json.dumps(res, indent=1))
