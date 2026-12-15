# metrics.py board.kicad_pcb — check-only: RF nets, vias, length, decoupling distance, keep-in, sides
import pcbnew, sys, json, math, statistics, collections
b = pcbnew.LoadBoard(sys.argv[1]); mm = pcbnew.ToMM
RF = ["/Modem and SIM/LTE_ANT", "/GNSS/GNSS_ANT", "/Host and flash/HOST_RF", "/Host and flash/RF_MATCH1", "/Host and flash/RF_MATCH2", "/Host and flash/BLE_UFL"]
DEC = {"C31": "U5.10", "C32": "U5.22", "C33": "U5.36", "C34": "U5.47", "C30": "U5.48", "C36": "U5.43", "C37": "U5.33", "C39": "U5.33", "C35": "U5.45", "C43": "U8.8",
       "C80": "U10.B1", "C81": "U10.J4", "C4": "U3.42", "C5": "U3.43", "C6": "U3.42", "C7": "U3.43", "C1": "U3.43", "C2": "U3.42", "C3": "U3.43", "C8": "U1.2", "C9": "L1.2", "C22": "U3.24", "C26": "U3.14"}
fps = {f.GetReference(): f for f in b.GetFootprints()}
def pad(ref, num): return next(p for p in fps[ref].Pads() if p.GetNumber() == num and p.IsOnCopperLayer())
tr = [t for t in b.GetTracks()]
vias = [t for t in tr if t.Type() == pcbnew.PCB_VIA_T]; segs = [t for t in tr if t.Type() != pcbnew.PCB_VIA_T]
out = {"vias": len(vias), "segments": len(segs), "track_length_mm": round(sum(mm(s.GetLength()) for s in segs), 1), "rf": {}}
for n in RF:
    s = [x for x in segs if x.GetNetname() == n]
    out["rf"][n] = {"vias": sum(v.GetNetname() == n for v in vias), "length_mm": round(sum(mm(x.GetLength()) for x in s), 2),
                    "widths": sorted({mm(x.GetWidth()) for x in s}), "layers": sorted({b.GetLayerName(x.GetLayer()) for x in s})}
d = {}
for c, t in DEC.items():
    ref, num = t.split("."); a = pad(c, "1").GetPosition(); q = pad(ref, num).GetPosition()
    d[c] = round(mm(math.hypot(a.x - q.x, a.y - q.y)), 2)
out["decoupling_mm"] = d; out["decoupling_median_mm"] = round(statistics.median(d.values()), 2)
out["all_top"] = all(f.GetLayer() == pcbnew.F_Cu for f in fps.values()); out["footprints"] = len(fps)
c0 = fps["J20"].GetPosition(); bad = []
for r, f in fps.items():
    if r == "J20": continue
    cy = f.GetCourtyard(pcbnew.F_CrtYd).BBox()
    if not (mm(cy.GetLeft() - c0.x) >= -15.0001 and mm(cy.GetRight() - c0.x) <= 15.0001 and mm(cy.GetTop() - c0.y) >= -14.0001 and mm(cy.GetBottom() - c0.y) <= 14.0001): bad.append(r)
out["outside_keepin"] = bad
out["pos"] = {r: [round(mm(fps[r].GetPosition().x - c0.x), 2), round(mm(fps[r].GetPosition().y - c0.y), 2), fps[r].GetOrientationDegrees()] for r in ("U3", "U5", "U10", "U8", "U1", "L1", "J1", "J2", "J10", "Y1", "Y2", "L4", "L5", "L6")}
print(json.dumps(out, indent=1))
