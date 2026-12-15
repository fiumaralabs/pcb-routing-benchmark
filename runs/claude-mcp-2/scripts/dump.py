import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1])
for f in sorted(b.GetFootprints(),key=lambda f:f.GetReference()):
    bb=f.GetBoundingBox(False,False) if hasattr(f,'GetBoundingBox') else None
    cy=f.GetCourtyard(pcbnew.F_CrtYd).BBox() if f.GetCourtyard(pcbnew.F_CrtYd).OutlineCount() else bb
    p=f.GetPosition()
    print(f"{f.GetReference():5s} {f.GetValue()[:18]:18s} pos=({p.x/1e6:.2f},{p.y/1e6:.2f}) crt={cy.GetWidth()/1e6:.2f}x{cy.GetHeight()/1e6:.2f} off=({(cy.GetCenter().x-p.x)/1e6:.2f},{(cy.GetCenter().y-p.y)/1e6:.2f}) pads={len(f.Pads())}")
    if '-v' in sys.argv:
        for pd in f.Pads():
            q=pd.GetPosition()
            print(f"    {pd.GetNumber():4s} {pd.GetNetname():40s} ({(q.x-p.x)/1e6:.2f},{(q.y-p.y)/1e6:.2f}) {pd.GetSize().x/1e6:.2f}x{pd.GetSize().y/1e6:.2f}")
