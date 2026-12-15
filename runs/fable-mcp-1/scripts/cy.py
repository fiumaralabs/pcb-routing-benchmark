# read-only: courtyard bboxes of given refs. usage: cy.py board REF...
import sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); mm = pcbnew.ToMM
for fp in b.GetFootprints():
    if fp.GetReference() in sys.argv[2:]:
        bb = fp.GetCourtyard(pcbnew.F_CrtYd).BBox(); p = fp.GetPosition()
        print(f"{fp.GetReference():5} pos ({mm(p.x):.3f},{mm(p.y):.3f}) rot {fp.GetOrientationDegrees():.0f} cy x {mm(bb.GetLeft()):.3f}..{mm(bb.GetRight()):.3f} y {mm(bb.GetTop()):.3f}..{mm(bb.GetBottom()):.3f}")
