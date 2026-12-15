import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1])
for fp in sorted(b.GetFootprints(), key=lambda f:f.GetReference()):
    bb=fp.GetBoundingBox(False,False)
    print(f"{fp.GetReference():5s} {fp.GetValue()[:20]:20s} {fp.GetFPIDAsString()[:45]:45s} {pcbnew.ToMM(bb.GetWidth()):.2f}x{pcbnew.ToMM(bb.GetHeight()):.2f} npads={len(fp.Pads())} pos={pcbnew.ToMM(fp.GetPosition().x):.2f},{pcbnew.ToMM(fp.GetPosition().y):.2f} dnp={fp.IsDNP()}")
    if len(fp.Pads())<=12 and fp.GetReference()!='J20':
        print("     ", " ".join(f"{p.GetNumber()}:{p.GetNetname()}" for p in fp.Pads()))
