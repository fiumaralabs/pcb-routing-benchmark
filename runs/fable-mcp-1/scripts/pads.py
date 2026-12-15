import sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1])
mm = pcbnew.ToMM
refs = sys.argv[2:]
for fp in b.GetFootprints():
    if fp.GetReference() not in refs: continue
    p0 = fp.GetPosition()
    print("==", fp.GetReference(), fp.GetFPID().GetUniStringLibItemName(), "attrs", fp.GetAttributes())
    for pad in fp.Pads():
        p = pad.GetPosition(); s = pad.GetSize()
        ls = pad.GetLayerSet()
        layers = [b.GetLayerName(l) for l in ls.Seq()]
        print(f"  {pad.GetNumber():>4} ({mm(p.x-p0.x):8.3f},{mm(p.y-p0.y):8.3f}) {mm(s.x):.3f}x{mm(s.y):.3f} shape={pad.GetShape()} attr={pad.GetAttribute()} drill={mm(pad.GetDrillSize().x):.2f} prop={pad.GetProperty()} net={pad.GetNetname()} L={','.join(layers)}")
