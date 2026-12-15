"""Dump footprints/pads/nets of the input board to JSON (read-only)."""
import json, sys
import pcbnew
MM = pcbnew.ToMM
b = pcbnew.LoadBoard(sys.argv[1])
out = []
shape_names = {pcbnew.PAD_SHAPE_CIRCLE: "circle", pcbnew.PAD_SHAPE_RECT: "rect", pcbnew.PAD_SHAPE_OVAL: "oval",
               pcbnew.PAD_SHAPE_ROUNDRECT: "roundrect", pcbnew.PAD_SHAPE_TRAPEZOID: "trapezoid",
               pcbnew.PAD_SHAPE_CHAMFERED_RECT: "chamfered", pcbnew.PAD_SHAPE_CUSTOM: "custom"}
attr_names = {pcbnew.PAD_ATTRIB_PTH: "pth", pcbnew.PAD_ATTRIB_SMD: "smd", pcbnew.PAD_ATTRIB_NPTH: "npth", pcbnew.PAD_ATTRIB_CONN: "conn"}
for fp in b.GetFootprints():
    pos = fp.GetPosition()
    cy = fp.GetCourtyard(pcbnew.F_CrtYd).BBox()
    bb = fp.GetBoundingBox(False)
    pads = []
    for p in fp.Pads():
        pp = p.GetPosition()
        sz = p.GetSize(pcbnew.F_Cu) if p.IsOnLayer(pcbnew.F_Cu) else p.GetSize(pcbnew.B_Cu)
        lay = p.GetLayerSet()
        ebb = p.GetBoundingBox()
        pads.append(dict(
            num=p.GetNumber(), net=p.GetNetname(), shape=shape_names.get(p.GetShape(pcbnew.F_Cu if p.IsOnLayer(pcbnew.F_Cu) else pcbnew.B_Cu), "?"),
            attr=attr_names.get(p.GetAttribute(), "?"),
            x=MM(pp.x - pos.x), y=MM(pp.y - pos.y), w=MM(sz.x), h=MM(sz.y),
            rot=p.GetOrientationDegrees(),
            drill=[MM(p.GetDrillSize().x), MM(p.GetDrillSize().y)],
            layers=[b.GetLayerName(l) for l in lay.Seq() if pcbnew.IsCopperLayer(l)],
            bbox=[MM(ebb.GetLeft() - pos.x), MM(ebb.GetTop() - pos.y), MM(ebb.GetRight() - pos.x), MM(ebb.GetBottom() - pos.y)],
            pinfunc=p.GetPinFunction(), pintype=p.GetPinType(),
            rr=p.GetRoundRectRadiusRatio(pcbnew.F_Cu) if p.IsOnLayer(pcbnew.F_Cu) else 0,
        ))
    out.append(dict(ref=fp.GetReference(), value=fp.GetValue(), fpid=str(fp.GetFPID().GetUniStringLibId()),
                    x=MM(pos.x), y=MM(pos.y), rot=fp.GetOrientationDegrees(), dnp=fp.IsDNP(),
                    courtyard=[MM(cy.GetLeft() - pos.x), MM(cy.GetTop() - pos.y), MM(cy.GetRight() - pos.x), MM(cy.GetBottom() - pos.y)],
                    bbox=[MM(bb.GetLeft() - pos.x), MM(bb.GetTop() - pos.y), MM(bb.GetRight() - pos.x), MM(bb.GetBottom() - pos.y)],
                    sheet=fp.GetSheetname(), pads=pads))
json.dump(out, open(sys.argv[2], "w"), indent=1)
print(len(out), "footprints", sum(len(f["pads"]) for f in out), "pads")
