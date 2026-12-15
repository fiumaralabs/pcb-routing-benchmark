import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1])
mm = pcbnew.ToMM
for fp in sorted(b.GetFootprints(), key=lambda f: f.GetReference()):
    cy = fp.GetCourtyard(pcbnew.F_CrtYd)
    bb = cy.BBox() if cy.OutlineCount() else fp.GetBoundingBox(False, False)
    pos = fp.GetPosition()
    print(f"{fp.GetReference():5s} {fp.GetFPID().GetLibItemName()!s:40s} crt {mm(bb.GetWidth()):.2f}x{mm(bb.GetHeight()):.2f} off({mm(bb.GetCenter().x-pos.x):.2f},{mm(bb.GetCenter().y-pos.y):.2f}) pads={len(fp.Pads())} dnp={fp.IsDNP()} val={fp.GetValue()}")
    if len(fp.Pads()) <= 8:
        for p in fp.Pads():
            print(f"      pad {p.GetNumber():3s} {p.GetNetname():40s} at ({mm(p.GetPosition().x-pos.x):.3f},{mm(p.GetPosition().y-pos.y):.3f}) size {mm(p.GetSize().x):.2f}x{mm(p.GetSize().y):.2f}")
