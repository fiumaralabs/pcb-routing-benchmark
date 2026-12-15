# read-only board dump: footprints, courtyard sizes, pads, nets
import sys, json, pcbnew
b = pcbnew.LoadBoard(sys.argv[1])
mm = pcbnew.ToMM
out = {"fps": {}, "nets": {}}
for fp in b.GetFootprints():
    ref = fp.GetReference()
    cy = fp.GetCourtyard(pcbnew.F_CrtYd)
    bb = cy.BBox() if cy.OutlineCount() else fp.GetBoundingBox(False)
    pos = fp.GetPosition()
    pads = []
    for p in fp.Pads():
        pp = p.GetPosition()
        pads.append({"n": p.GetNumber(), "net": p.GetNetname(), "x": round(mm(pp.x - pos.x), 4), "y": round(mm(pp.y - pos.y), 4),
                     "w": round(mm(p.GetSize(pcbnew.F_Cu).x), 3), "h": round(mm(p.GetSize(pcbnew.F_Cu).y), 3),
                     "layers": [b.GetLayerName(l) for l in p.GetLayerSet().CuStack()], "drill": round(mm(p.GetDrillSize().x), 3),
                     "shape": p.GetShape(pcbnew.F_Cu), "attr": p.GetAttribute()})
        out["nets"].setdefault(p.GetNetname(), []).append(ref + "." + p.GetNumber())
    out["fps"][ref] = {"val": fp.GetValue(), "fp": str(fp.GetFPID().GetLibItemName()), "x": mm(pos.x), "y": mm(pos.y), "rot": fp.GetOrientationDegrees(),
                       "side": "F" if fp.GetLayer() == pcbnew.F_Cu else "B",
                       "cy": [round(mm(bb.GetLeft() - pos.x), 3), round(mm(bb.GetTop() - pos.y), 3), round(mm(bb.GetRight() - pos.x), 3), round(mm(bb.GetBottom() - pos.y), 3)],
                       "pads": pads}
json.dump(out, open(sys.argv[2], "w"), indent=1)
print(len(out["fps"]), "footprints", len(out["nets"]), "nets")
