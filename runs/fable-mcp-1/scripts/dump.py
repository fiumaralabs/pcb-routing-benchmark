import sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1])
mm = pcbnew.ToMM
for fp in sorted(b.GetFootprints(), key=lambda f: f.GetReference()):
    bb = fp.GetBoundingBox(False)
    cy = fp.GetCourtyard(pcbnew.F_CrtYd)
    cbb = cy.BBox() if cy.OutlineCount() else bb
    p = fp.GetPosition()
    print(f"FP {fp.GetReference()} {fp.GetFPID().GetUniStringLibItemName()} val={fp.GetValue()} pos=({mm(p.x):.3f},{mm(p.y):.3f}) rot={fp.GetOrientationDegrees()} bbox={mm(bb.GetWidth()):.2f}x{mm(bb.GetHeight()):.2f} crtyd=({mm(cbb.GetLeft()-p.x):.2f},{mm(cbb.GetTop()-p.y):.2f})..({mm(cbb.GetRight()-p.x):.2f},{mm(cbb.GetBottom()-p.y):.2f}) npads={len(list(fp.Pads()))} dnp={fp.IsDNP()}")
