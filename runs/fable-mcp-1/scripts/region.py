# read-only: list tracks/vias/pads intersecting a box. usage: region.py board x1 y1 x2 y2
import sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); mm = pcbnew.ToMM
x1, y1, x2, y2 = map(float, sys.argv[2:6])
def inb(x, y): return x1 <= x <= x2 and y1 <= y <= y2
for t in b.GetTracks():
    s, e = t.GetStart(), t.GetEnd()
    if t.GetClass() == 'PCB_VIA':
        if inb(mm(s.x), mm(s.y)):
            print(f"VIA  {t.GetNetname():34} ({mm(s.x):.3f},{mm(s.y):.3f}) d{mm(t.GetWidth(pcbnew.F_Cu)):.2f}")
    elif inb(mm(s.x), mm(s.y)) or inb(mm(e.x), mm(e.y)) or (min(mm(s.x), mm(e.x)) <= x2 and max(mm(s.x), mm(e.x)) >= x1 and min(mm(s.y), mm(e.y)) <= y2 and max(mm(s.y), mm(e.y)) >= y1):
        print(f"{b.GetLayerName(t.GetLayer()):6} {t.GetNetname():34} ({mm(s.x):.3f},{mm(s.y):.3f})->({mm(e.x):.3f},{mm(e.y):.3f}) w{mm(t.GetWidth()):.3f}")
for fp in b.GetFootprints():
    for pad in fp.Pads():
        p = pad.GetPosition()
        if inb(mm(p.x), mm(p.y)):
            bb = pad.GetBoundingBox()
            print(f"PAD  {fp.GetReference()}.{pad.GetNumber():<4} {pad.GetNetname():30} ({mm(p.x):.3f},{mm(p.y):.3f}) x {mm(bb.GetLeft()):.3f}..{mm(bb.GetRight()):.3f} y {mm(bb.GetTop()):.3f}..{mm(bb.GetBottom()):.3f}")
