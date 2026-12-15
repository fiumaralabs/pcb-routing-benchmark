"""Final structural checks on the delivered board (read-only)."""
import sys, json
import pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); mm = pcbnew.ToMM
fps = list(b.GetFootprints())
bottom = [f.GetReference() for f in fps if f.IsFlipped()]
j20 = [f for f in fps if f.GetReference() == "J20"][0]
cast = [p for p in j20.Pads() if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH]
edge = [d for d in b.GetDrawings() if d.GetLayer() == pcbnew.Edge_Cuts]
bb = b.GetBoardEdgesBoundingBox()
worst = (99, None)
for f in fps:
    if f is j20: continue
    cy = f.GetCourtyard(pcbnew.F_CrtYd)
    r = cy.BBox()
    for p in cast:
        q = p.GetBoundingBox()
        dx = max(q.GetLeft() - r.GetRight(), r.GetLeft() - q.GetRight(), 0)
        dy = max(q.GetTop() - r.GetBottom(), r.GetTop() - q.GetBottom(), 0)
        d = mm((dx * dx + dy * dy) ** 0.5)
        if d < worst[0]: worst = (round(d, 3), f.GetReference())
out = dict(footprints=len(fps), bottom_side=bottom, j20_pos_mm=[mm(j20.GetPosition().x), mm(j20.GetPosition().y)],
           j20_rot=j20.GetOrientationDegrees(), edge_items=len(edge),
           outline_mm=[round(mm(bb.GetWidth()), 3), round(mm(bb.GetHeight()), 3)],
           min_courtyard_to_castellation_pad_mm=worst,
           zones=[(b.GetLayerName(z.GetLayer()), z.GetNetname()) for z in b.Zones()][:3], n_zones=len(list(b.Zones())))
print(json.dumps(out))
