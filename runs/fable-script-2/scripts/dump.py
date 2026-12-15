import pcbnew, json, sys
b = pcbnew.LoadBoard(sys.argv[1])
out = {"fps": {}, "nets": {}}
mm = pcbnew.ToMM
for fp in b.GetFootprints():
    ref = fp.GetReference()
    pos = fp.GetPosition()
    cy = fp.GetCourtyard(pcbnew.F_CrtYd)
    cb = cy.BBox() if cy.OutlineCount() else None
    d = {"value": fp.GetValue(), "fpid": fp.GetFPIDAsString(), "pos": [mm(pos.x), mm(pos.y)],
         "rot": fp.GetOrientationDegrees(), "layer": fp.GetLayerName(), "dnp": fp.IsDNP(),
         "attrs": fp.GetAttributes(),
         "crt": [mm(cb.GetLeft()-pos.x), mm(cb.GetTop()-pos.y), mm(cb.GetRight()-pos.x), mm(cb.GetBottom()-pos.y)] if cb else None,
         "pads": []}
    bb = fp.GetBoundingBox(False)
    d["bbox"] = [mm(bb.GetLeft()-pos.x), mm(bb.GetTop()-pos.y), mm(bb.GetRight()-pos.x), mm(bb.GetBottom()-pos.y)]
    for p in fp.Pads():
        pp = p.GetPosition()
        ls = [b.GetLayerName(l) for l in p.GetLayerSet().Seq()]
        d["pads"].append({"num": p.GetNumber(), "net": p.GetNetname(), "x": mm(pp.x-pos.x), "y": mm(pp.y-pos.y),
                          "sx": mm(p.GetSize(pcbnew.F_Cu).x), "sy": mm(p.GetSize(pcbnew.F_Cu).y),
                          "shape": p.GetShape(pcbnew.F_Cu), "attr": p.GetAttribute(), "drill": mm(p.GetDrillSize().x),
                          "layers": ls, "pinfn": p.GetPinFunction(), "pintype": p.GetPinType(), "prop": p.GetProperty()})
        out["nets"].setdefault(p.GetNetname(), []).append(f"{ref}.{p.GetNumber()}")
    out["fps"][ref] = d
json.dump(out, open(sys.argv[2], "w"), indent=1)
print(len(out["fps"]), "fps", len(out["nets"]), "nets")
ds = b.GetDesignSettings()
print("layers", b.GetCopperLayerCount(), [b.GetLayerName(l) for l in b.GetEnabledLayers().CuStack()])
print("minclr", mm(ds.m_MinClearance), "edge", mm(ds.m_CopperEdgeClearance), "holeclr", mm(ds.m_HoleClearance), "h2h", mm(ds.m_HoleToHoleMin), "minvia", mm(ds.m_ViasMinSize), "mindrill", mm(ds.m_MinThroughDrill), "annular", mm(ds.m_ViasMinAnnularWidth), "track", mm(ds.m_TrackMinWidth))
