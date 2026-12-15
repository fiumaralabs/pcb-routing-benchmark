# read-only: absolute pad positions/sizes for nets matching any substring arg
import sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); mm = pcbnew.ToMM
for fp in b.GetFootprints():
    for pad in fp.Pads():
        n = pad.GetNetname()
        if any(s in n for s in sys.argv[2:]):
            p = pad.GetPosition(); bb = pad.GetBoundingBox()
            print(f"{n:36} {fp.GetReference()}.{pad.GetNumber():<4} ({mm(p.x):.4f},{mm(p.y):.4f}) bbox x {mm(bb.GetLeft()):.3f}..{mm(bb.GetRight()):.3f} y {mm(bb.GetTop()):.3f}..{mm(bb.GetBottom()):.3f}")
