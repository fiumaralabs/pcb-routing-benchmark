import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1])
for ref in sys.argv[2:]:
    fp = b.FindFootprintByReference(ref)
    o = fp.GetPosition()
    print(ref, "layer", fp.GetLayerName(), "bbox", [round(pcbnew.ToMM(v),2) for v in (fp.GetBoundingBox(False,False).GetLeft()-o.x, fp.GetBoundingBox(False,False).GetTop()-o.y, fp.GetBoundingBox(False,False).GetRight()-o.x, fp.GetBoundingBox(False,False).GetBottom()-o.y)])
    cy = fp.GetCourtyard(pcbnew.F_CrtYd).BBox()
    print(" courtyard", [round(pcbnew.ToMM(v),2) for v in (cy.GetLeft()-o.x, cy.GetTop()-o.y, cy.GetRight()-o.x, cy.GetBottom()-o.y)])
    for pd in fp.Pads():
        p = pd.GetPosition()-o
        s = pd.GetSize()
        print(f"  {pd.GetNumber():4} ({pcbnew.ToMM(p.x):7.3f},{pcbnew.ToMM(p.y):7.3f}) {pcbnew.ToMM(s.x):.2f}x{pcbnew.ToMM(s.y):.2f} {','.join(pd.GetLayerSet().Seq() and [b.GetLayerName(l) for l in pd.GetLayerSet().Seq()])[:30]:30} {pd.GetNetname()}")
