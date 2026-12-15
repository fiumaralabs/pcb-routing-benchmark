import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1])
mm = pcbnew.ToMM
seen=set()
for fp in sorted(b.GetFootprints(), key=lambda f: f.GetReference()):
    name = fp.GetFPID().GetLibItemName().wx_str()
    if name in seen: continue
    seen.add(name)
    o = fp.GetPosition()
    cy = fp.GetCourtyard(pcbnew.F_CrtYd)
    if cy.OutlineCount()==0: print(name,'no crtyd'); continue
    bb = cy.BBox()
    print(f"{fp.GetReference():5s} {name:40s} crt x[{mm(bb.GetLeft()-o.x):6.3f},{mm(bb.GetRight()-o.x):6.3f}] y[{mm(bb.GetTop()-o.y):6.3f},{mm(bb.GetBottom()-o.y):6.3f}] h={fp.GetLayerName()}")
