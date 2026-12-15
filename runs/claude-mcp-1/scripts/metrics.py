import pcbnew, json, math, statistics
b = pcbnew.LoadBoard("out/c1.kicad_pcb"); mm = pcbnew.ToMM
bb = b.GetBoardEdgesBoundingBox()
tracks = [t for t in b.GetTracks() if t.GetClass() == "PCB_TRACK"]
vias = [t for t in b.GetTracks() if t.GetClass() == "PCB_VIA"]
RF = ["/Modem and SIM/LTE_ANT", "/GNSS/GNSS_ANT", "/Host and flash/HOST_RF", "/Host and flash/RF_MATCH1", "/Host and flash/RF_MATCH2", "/Host and flash/BLE_UFL"]
rf = {}
for n in RF:
    ts = [t for t in tracks if t.GetNetname() == n]
    rf[n] = {"length_mm": round(sum(mm(t.GetLength()) for t in ts), 3), "vias": sum(1 for v in vias if v.GetNetname() == n),
             "widths_mm": sorted({round(mm(t.GetWidth()), 3) for t in ts}), "layers": sorted({b.GetLayerName(t.GetLayer()) for t in ts})}
ICS = ["U1", "U3", "U5", "U8", "U10"]
icpads = [(p.GetNetname(), p.GetPosition()) for r in ICS for p in b.FindFootprintByReference(r).Pads() if p.GetNetname() and p.GetNetname() != "GND"]
dec = {}
for fp in b.GetFootprints():
    r = fp.GetReference()
    if not r.startswith("C"): continue
    best = None
    for p in fp.Pads():
        n = p.GetNetname()
        if not n or n == "GND": continue
        for (pn, q) in icpads:
            if pn == n:
                d = mm((p.GetPosition() - q).EuclideanNorm())
                best = d if best is None else min(best, d)
    if best is not None: dec[r] = round(best, 2)
print(json.dumps({
  "board_mm": [round(mm(bb.GetWidth()), 2), round(mm(bb.GetHeight()), 2)],
  "area_mm2": round(mm(bb.GetWidth()) * mm(bb.GetHeight()), 1),
  "vias": len(vias), "track_segments": len(tracks),
  "track_length_mm": round(sum(mm(t.GetLength()) for t in tracks), 1),
  "rf": rf, "decoupling_mm": dec, "decoupling_median_mm": round(statistics.median(dec.values()), 2),
  "footprints": len(b.GetFootprints()), "bottom_footprints": sum(1 for f in b.GetFootprints() if f.GetLayer() == pcbnew.B_Cu),
  "zones": [(b.GetLayerName(z.GetLayer()), z.GetNetname()) for z in b.Zones()]}, indent=1))
