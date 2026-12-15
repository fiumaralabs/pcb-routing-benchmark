import sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1])
mm = pcbnew.ToMM
refs = sys.argv[2:]
for fp in b.GetFootprints():
    if fp.GetReference() not in refs: continue
    p0 = fp.GetPosition()
    print("==", fp.GetReference(), fp.GetFPID().GetUniStringLibItemName())
    for pad in fp.Pads():
        p = pad.GetPosition(); s = pad.GetSize()
        n = pad.GetNetname().split('/')[-1]
        if n.startswith('unconnected'): n = 'NC'
        ls = pad.GetLayerSet()
        lay = 'F' if ls.Contains(pcbnew.F_Cu) else ''
        lay += 'B' if ls.Contains(pcbnew.B_Cu) else ''
        if not lay: lay = 'paste/mask-only'
        print(f"  {pad.GetNumber():>4} ({mm(p.x-p0.x):7.3f},{mm(p.y-p0.y):7.3f}) {mm(s.x):.3f}x{mm(s.y):.3f} sh={pad.GetShape()} {lay} {n}")
