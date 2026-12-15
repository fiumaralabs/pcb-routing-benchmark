# rfdist.py board — straight-line pad distances along the RF chains (check only)
import pcbnew, sys, math
b = pcbnew.LoadBoard(sys.argv[1]); fps = {f.GetReference(): f for f in b.GetFootprints()}; c0 = fps["J20"].GetPosition()
def P(s):
    r, n = s.split("."); p = next(p for p in fps[r].Pads() if p.GetNumber() == n and p.IsOnCopperLayer()).GetPosition()
    return pcbnew.ToMM(p.x - c0.x), pcbnew.ToMM(p.y - c0.y)
for a, q in [("U3.35", "J1.1"), ("U10.B9", "J10.1"), ("U5.31", "L4.1"), ("L4.2", "L5.1"), ("L4.2", "C40.1"), ("L5.2", "L6.1"), ("L5.2", "C41.1"), ("L6.2", "J2.1"), ("L6.2", "C42.1"), ("U5.31", "J2.1"),
             ("U1.2", "C8.1"), ("U1.4", "L1.1"), ("L1.2", "C9.1"), ("U5.4", "Y1.1"), ("U5.5", "Y1.3")]:
    try:
        A, Q = P(a), P(q); print(a, "(%.2f,%.2f)" % A, q, "(%.2f,%.2f)" % Q, "d=%.2f" % math.hypot(A[0] - Q[0], A[1] - Q[1]))
    except StopIteration: print(a, q, "n/a")
