import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from common import *
from placement import GROUPS, KEEPIN
src, dst = sys.argv[1], sys.argv[2]
frames = len(sys.argv) > 3 and sys.argv[3] == "frames"
b = pcbnew.LoadBoard(src)
# outline
x0, y0, x1, y1 = -BW/2, -BH/2, BW/2, BH/2
if not any(d.GetLayer() == pcbnew.Edge_Cuts for d in b.Drawings()):
    r = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_RECT)
    r.SetStart(P(x0, y0)); r.SetEnd(P(x1, y1)); r.SetLayer(pcbnew.Edge_Cuts); r.SetWidth(mm(0.05))
    b.Add(r)
if frames: frame(b, "place", "board outline")
for name, items in GROUPS:
    for ref, x, y, rot in items:
        fp = b.FindFootprintByReference(ref)
        fp.SetOrientationDegrees(rot)
        fp.SetPosition(P(x, y))
    if frames: frame(b, "place", name)
b.Save(dst)
# ---- checks ----
def cbox(fp):
    cy = fp.GetCourtyard(pcbnew.F_CrtYd)
    bb = cy.BBox()
    return (pcbnew.ToMM(bb.GetLeft()) - OX, pcbnew.ToMM(bb.GetTop()) - OY,
            pcbnew.ToMM(bb.GetRight()) - OX, pcbnew.ToMM(bb.GetBottom()) - OY)
fps = [f for f in b.GetFootprints() if f.GetReference() != "J20"]
boxes = {f.GetReference(): cbox(f) for f in fps}
bad = 0
refs = sorted(boxes)
for i, a in enumerate(refs):
    A = boxes[a]
    for c in refs[i+1:]:
        C = boxes[c]
        ox = min(A[2], C[2]) - max(A[0], C[0]); oy = min(A[3], C[3]) - max(A[1], C[1])
        if ox > 0.001 and oy > 0.001:
            print(f"OVERLAP {a} {c} by {ox:.3f} x {oy:.3f}"); bad += 1
    for k in KEEPIN:
        ox = min(A[2], k[2]) - max(A[0], k[0]); oy = min(A[3], k[3]) - max(A[1], k[1])
        if ox > 0.001 and oy > 0.001:
            print(f"KEEPIN {a} {k} by {ox:.3f} x {oy:.3f}"); bad += 1
    if A[0] < x0 + 0.2 or A[2] > x1 - 0.2 or A[1] < y0 + 0.2 or A[3] > y1 - 0.2:
        print(f"EDGE {a} {A}"); bad += 1
print("problems:", bad)
