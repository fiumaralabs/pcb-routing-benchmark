# checking only: list copper items inside a window (abs mm): win.py x1 y1 x2 y2
import pcbnew, sys
b = pcbnew.LoadBoard('out/c1.kicad_pcb'); mm = pcbnew.ToMM
x1, y1, x2, y2 = map(float, sys.argv[1:5])
inb = lambda x, y: x1 <= x <= x2 and y1 <= y <= y2
for f in b.GetFootprints():
    for p in f.Pads():
        bb = p.GetBoundingBox(); l, r, t, bt = mm(bb.GetLeft()), mm(bb.GetRight()), mm(bb.GetTop()), mm(bb.GetBottom())
        if l <= x2 and r >= x1 and t <= y2 and bt >= y1 and p.GetNumber():
            print(f'PAD {f.GetReference()}.{p.GetNumber()} {p.GetNetname()[-22:]} x{l:.3f}..{r:.3f} y{t:.3f}..{bt:.3f}')
for t in b.GetTracks():
    s, e = t.GetStart(), t.GetEnd(); sx, sy, ex, ey = mm(s.x), mm(s.y), mm(e.x), mm(e.y)
    if t.Type() == pcbnew.PCB_VIA_T:
        if inb(sx, sy): print(f'VIA {t.GetNetname()[-22:]} ({sx:.3f},{sy:.3f})')
    elif min(sx, ex) <= x2 and max(sx, ex) >= x1 and min(sy, ey) <= y2 and max(sy, ey) >= y1:
        print(f'TRK {t.GetLayerName()} {t.GetNetname()[-22:]} ({sx:.3f},{sy:.3f})-({ex:.3f},{ey:.3f}) w{mm(t.GetWidth())} {t.m_Uuid.AsString()[:8]}')
