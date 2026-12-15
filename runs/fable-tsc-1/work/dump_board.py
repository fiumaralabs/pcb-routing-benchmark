import pcbnew, json, sys
b = pcbnew.LoadBoard(sys.argv[1])
out = {"footprints": [], "nets": {}}
for fp in sorted(b.GetFootprints(), key=lambda f: f.GetReference()):
    pos = fp.GetPosition()
    bb = fp.GetBoundingBox(False)
    cy = fp.GetCourtyard(pcbnew.F_CrtYd).BBox()
    d = {"ref": fp.GetReference(), "value": fp.GetValue(), "fpid": fp.GetFPIDAsString(),
         "x": pcbnew.ToMM(pos.x), "y": pcbnew.ToMM(pos.y), "rot": fp.GetOrientationDegrees(),
         "layer": fp.GetLayerName(),
         "bbox": [pcbnew.ToMM(bb.GetLeft()-pos.x), pcbnew.ToMM(bb.GetTop()-pos.y), pcbnew.ToMM(bb.GetRight()-pos.x), pcbnew.ToMM(bb.GetBottom()-pos.y)],
         "crtyd": [pcbnew.ToMM(cy.GetLeft()-pos.x), pcbnew.ToMM(cy.GetTop()-pos.y), pcbnew.ToMM(cy.GetRight()-pos.x), pcbnew.ToMM(cy.GetBottom()-pos.y)],
         "attrs": fp.GetAttributes(), "dnp": fp.IsDNP(),
         "pads": []}
    for pad in fp.Pads():
        pp = pad.GetPosition()
        sz = pad.GetSize(pcbnew.F_Cu) if hasattr(pad, 'GetSize') else None
        ls = [b.GetLayerName(l) for l in pad.GetLayerSet().Seq()]
        d["pads"].append({"num": pad.GetNumber(), "net": pad.GetNetname(),
            "x": round(pcbnew.ToMM(pp.x-pos.x),4), "y": round(pcbnew.ToMM(pp.y-pos.y),4),
            "w": pcbnew.ToMM(sz.x), "h": pcbnew.ToMM(sz.y),
            "shape": pad.ShapeName(pcbnew.F_Cu) if hasattr(pad,'ShapeName') else str(pad.GetShape(pcbnew.F_Cu)),
            "attr": pad.GetAttribute(), "drill": pcbnew.ToMM(pad.GetDrillSize().x),
            "rot": pad.GetOrientationDegrees(),
            "layers": ls,
            "rr": pad.GetRoundRectRadiusRatio(pcbnew.F_Cu)})
        if pad.GetShape(pcbnew.F_Cu) == pcbnew.PAD_SHAPE_CUSTOM:
            o = pad.GetEffectivePolygon(pcbnew.F_Cu, pcbnew.ERROR_INSIDE).Outline(0)
            d["pads"][-1]["poly"] = [[round(pcbnew.ToMM(o.CPoint(i).x-pos.x),4), round(pcbnew.ToMM(o.CPoint(i).y-pos.y),4)] for i in range(o.PointCount())]
    out["footprints"].append(d)
for code, net in b.GetNetsByNetcode().items():
    out["nets"][net.GetNetname()] = {"code": code, "class": net.GetNetClassName()}
json.dump(out, open(sys.argv[2], "w"), indent=1)
print(len(out["footprints"]), len(out["nets"]))
