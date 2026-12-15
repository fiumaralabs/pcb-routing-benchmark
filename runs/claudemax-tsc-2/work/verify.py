import pcbnew, sys, math
b = pcbnew.LoadBoard(sys.argv[1]); mm = pcbnew.ToMM
fps = list(b.GetFootprints())
edge = b.GetBoardEdgesBoundingBox()
print("footprints", len(fps), "bottom", sum(fp.IsFlipped() for fp in fps), "layers", b.GetCopperLayerCount())
print("outline mm", round(mm(edge.GetWidth()), 3), "x", round(mm(edge.GetHeight()), 3))
j = b.FindFootprintByReference("J20")
print("J20 at", round(mm(j.GetPosition().x) - mm(edge.Centre().x), 3), round(mm(j.GetPosition().y) - mm(edge.Centre().y), 3), "rot", j.GetOrientationDegrees())
# keep-in: courtyard distance to castellation pad inner edges (pads extend 1.0 mm inward)
cast = [p for p in j.Pads() if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH]
worst = (1e9, None)
for fp in fps:
    if fp.GetReference() == "J20": continue
    cy = fp.GetCourtyard(pcbnew.F_CrtYd)
    if not cy.OutlineCount(): continue
    bb = cy.BBox()
    for p in cast:
        pb = p.GetBoundingBox()
        dx = max(mm(pb.GetLeft()) - mm(bb.GetRight()), mm(bb.GetLeft()) - mm(pb.GetRight()), 0)
        dy = max(mm(pb.GetTop()) - mm(bb.GetBottom()), mm(bb.GetTop()) - mm(pb.GetBottom()), 0)
        d = math.hypot(dx, dy)
        if d < worst[0]: worst = (d, fp.GetReference(), p.GetNumber())
print("min courtyard-to-castellation distance mm", round(worst[0], 3), worst[1:], "(>= 0.5 required)")
print("tracks", sum(1 for t in b.GetTracks() if t.Type() == pcbnew.PCB_TRACE_T), "vias", sum(1 for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T), "zones", len(list(b.Zones())))
for z in b.Zones():
    if not z.GetIsRuleArea(): print("  zone", z.GetNetname(), b.GetLayerName(z.GetFirstLayer()), "filled", z.IsFilled())
