import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1])
tot=0
for fp in sorted(b.GetFootprints(), key=lambda f:-f.GetCourtyard(pcbnew.F_CrtYd).BBox().GetArea() if f.GetCourtyard(pcbnew.F_CrtYd).OutlineCount() else 0):
    c=fp.GetCourtyard(pcbnew.F_CrtYd)
    if c.OutlineCount()==0: print(fp.GetReference(),"no cy"); continue
    bb=c.BBox(); o=fp.GetPosition()
    w,h=pcbnew.ToMM(bb.GetWidth()),pcbnew.ToMM(bb.GetHeight()); tot+=w*h
    print(f"{fp.GetReference():5s} {w:.2f}x{h:.2f} off={pcbnew.ToMM(bb.Centre().x-o.x):.2f},{pcbnew.ToMM(bb.Centre().y-o.y):.2f}")
print("total",tot)
