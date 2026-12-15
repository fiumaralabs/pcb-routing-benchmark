import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1])
for fp in sorted(b.GetFootprints(), key=lambda f: f.GetReference()):
    bb = fp.GetBoundingBox(False, False)
    p = fp.GetPosition()
    pads = " ".join(f"{pd.GetNumber()}:{pd.GetNetname()}" for pd in fp.Pads())
    print(f"{fp.GetReference():5} {fp.GetFPIDAsString():50} pos=({pcbnew.ToMM(p.x):.2f},{pcbnew.ToMM(p.y):.2f}) bb={pcbnew.ToMM(bb.GetWidth()):.2f}x{pcbnew.ToMM(bb.GetHeight()):.2f} | {pads if len(pads)<600 else pads[:600]+'...'}")
