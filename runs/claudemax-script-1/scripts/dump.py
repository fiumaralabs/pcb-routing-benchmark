import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1])
mm = pcbnew.ToMM
for fp in sorted(b.GetFootprints(), key=lambda f: f.GetReference()):
    bb = fp.GetBoundingBox(False, False)
    cy = fp.GetCourtyard(pcbnew.F_CrtYd)
    cbb = cy.BBox() if cy.OutlineCount() else None
    print(f"{fp.GetReference():5s} {fp.GetValue()[:22]:22s} {fp.GetFPID().GetLibItemName().wx_str()[:38]:38s} bb={mm(bb.GetWidth()):.2f}x{mm(bb.GetHeight()):.2f} crt={'%.2fx%.2f'%(mm(cbb.GetWidth()),mm(cbb.GetHeight())) if cbb else None} pads={len(fp.Pads())} dnp={fp.IsDNP()}")
    for p in fp.Pads():
        if len(fp.Pads()) <= 12 or fp.GetReference() in ('U1','Q1'):
            print(f"      {p.GetNumber():>4s} {p.GetNetname():40s} off=({mm(p.GetPosition().x-fp.GetPosition().x):.3f},{mm(p.GetPosition().y-fp.GetPosition().y):.3f}) sz=({mm(p.GetSize(pcbnew.F_Cu).x):.3f},{mm(p.GetSize(pcbnew.F_Cu).y):.3f}) attr={p.GetAttribute()}")
