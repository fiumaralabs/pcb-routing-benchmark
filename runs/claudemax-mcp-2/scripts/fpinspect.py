# read-only inspection of the board
import sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1])
MM = 1e6
for fp in sorted(b.GetFootprints(), key=lambda f: f.GetReference()):
    bb = fp.GetBoundingBox(False)
    cy = fp.GetCourtyard(pcbnew.F_CrtYd)
    cbb = cy.BBox() if cy.OutlineCount() else None
    pads = list(fp.Pads())
    pos = fp.GetPosition()
    s = "%-5s %-28s %-48s pos=(%.2f,%.2f) bbox=%.2fx%.2f" % (fp.GetReference(), fp.GetValue()[:28], fp.GetFPIDAsString()[:48], pos.x/MM, pos.y/MM, bb.GetWidth()/MM, bb.GetHeight()/MM)
    if cbb: s += " crt=%.2fx%.2f (off %.2f,%.2f)" % (cbb.GetWidth()/MM, cbb.GetHeight()/MM, (cbb.GetCenter().x-pos.x)/MM, (cbb.GetCenter().y-pos.y)/MM)
    s += " pads=%d dnp=%s" % (len(pads), fp.IsDNP())
    print(s)
