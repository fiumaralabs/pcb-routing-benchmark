# Dump footprints (local pad geometry, all parked at rot 0) + nets for the tscircuit generator.
import pcbnew, json, sys
b = pcbnew.LoadBoard(sys.argv[1])
SHAPES = {pcbnew.PAD_SHAPE_RECT: "rect", pcbnew.PAD_SHAPE_ROUNDRECT: "roundrect", pcbnew.PAD_SHAPE_CIRCLE: "circle",
          pcbnew.PAD_SHAPE_OVAL: "oval", pcbnew.PAD_SHAPE_CUSTOM: "custom"}
out = {"footprints": [], "nets": {}}
for fp in b.GetFootprints():
    fx, fy = fp.GetPosition().x, fp.GetPosition().y
    pads = []
    for p in fp.Pads():
        cu = [b.GetLayerName(l) for l in p.GetLayerSet().CuStack()]
        if not cu:
            continue  # paste-only aperture pads
        bb = p.GetBoundingBox()
        pads.append({"num": p.GetNumber(), "net": p.GetNetname(),
                     "x": pcbnew.ToMM(p.GetPosition().x - fx), "y": pcbnew.ToMM(p.GetPosition().y - fy),
                     "sx": pcbnew.ToMM(p.GetSize(pcbnew.F_Cu).x), "sy": pcbnew.ToMM(p.GetSize(pcbnew.F_Cu).y),
                     "bbox": [pcbnew.ToMM(bb.GetLeft() - fx), pcbnew.ToMM(bb.GetTop() - fy), pcbnew.ToMM(bb.GetRight() - fx), pcbnew.ToMM(bb.GetBottom() - fy)],
                     "rot": p.GetOrientationDegrees(), "shape": SHAPES.get(p.GetShape(pcbnew.F_Cu), "?"),
                     "cu": cu, "pth": p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH,
                     "drill": pcbnew.ToMM(p.GetDrillSize().x)})
    cy = fp.GetCourtyard(pcbnew.F_CrtYd)
    cy = cy.BBox() if cy.OutlineCount() else None
    out["footprints"].append({"ref": fp.GetReference(), "fpid": fp.GetFPIDAsString(), "value": fp.GetValue(),
        "dnp": fp.IsDNP(), "pads": pads,
        "crtyd": None if cy is None else [pcbnew.ToMM(cy.GetLeft() - fx), pcbnew.ToMM(cy.GetTop() - fy), pcbnew.ToMM(cy.GetRight() - fx), pcbnew.ToMM(cy.GetBottom() - fy)]})
for code, n in b.GetNetsByNetcode().items():
    out["nets"][n.GetNetname()] = n.GetNetClassName()
json.dump(out, open(sys.argv[2], "w"), indent=1)
print(len(out["footprints"]), len(out["nets"]))
