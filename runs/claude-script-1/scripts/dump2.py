import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1])
for ref in sys.argv[2:]:
    fp=b.FindFootprintByReference(ref)
    o=fp.GetPosition()
    print(ref, fp.GetOrientationDegrees())
    for p in fp.Pads():
        q=p.GetPosition()-o
        print(f"  {p.GetNumber():4s} {pcbnew.ToMM(q.x):7.3f} {pcbnew.ToMM(q.y):7.3f} sz={pcbnew.ToMM(p.GetSize(pcbnew.F_Cu).x):.3f}x{pcbnew.ToMM(p.GetSize(pcbnew.F_Cu).y):.3f} attr={p.GetAttribute()} lay={p.GetLayerName()} sh={p.GetShape(pcbnew.F_Cu)} {p.GetNetname()}")
