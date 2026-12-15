import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1])
mm = pcbnew.ToMM
for ref in sys.argv[2:]:
    fp = b.FindFootprintByReference(ref)
    o = fp.GetPosition()
    print(ref, fp.GetFPID().GetLibItemName().wx_str())
    rows=[]
    for p in fp.Pads():
        s=p.GetSize(pcbnew.F_Cu)
        rows.append((p.GetNumber(), mm(p.GetPosition().x-o.x), mm(p.GetPosition().y-o.y), mm(s.x), mm(s.y), p.GetNetname(), p.GetLayerSet().Contains(pcbnew.F_Cu)))
    for r in rows:
        print("  %4s (%7.3f,%7.3f) %5.2fx%5.2f %s %s" % (r[0], r[1], r[2], r[3], r[4], r[5] if r[5] else '-', '' if r[6] else 'NOCU'))
