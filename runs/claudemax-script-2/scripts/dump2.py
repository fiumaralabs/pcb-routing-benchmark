import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1])
mm = pcbnew.ToMM
for ref in sys.argv[2:]:
    fp = b.FindFootprintByReference(ref)
    pos = fp.GetPosition()
    print(ref, fp.GetFPID().GetLibItemName())
    for g in fp.GraphicalItems():
        if g.GetLayer() in (pcbnew.F_CrtYd, pcbnew.F_Fab):
            bb=g.GetBoundingBox(); print("  gfx", b.GetLayerName(g.GetLayer()), mm(bb.GetLeft()-pos.x), mm(bb.GetTop()-pos.y), mm(bb.GetRight()-pos.x), mm(bb.GetBottom()-pos.y))
    for p in sorted(fp.Pads(), key=lambda p: (p.GetNumber().isdigit() and int(p.GetNumber()) or 0, p.GetNumber())):
        print(f"  pad {p.GetNumber():4s} {p.GetNetname():42s} ({mm(p.GetPosition().x-pos.x):7.3f},{mm(p.GetPosition().y-pos.y):7.3f}) {mm(p.GetSize().x):.2f}x{mm(p.GetSize().y):.2f} {p.GetShape()} layers={'F' if p.IsOnLayer(pcbnew.F_Cu) else ''}{'B' if p.IsOnLayer(pcbnew.B_Cu) else ''} attr={p.GetAttribute()}")
