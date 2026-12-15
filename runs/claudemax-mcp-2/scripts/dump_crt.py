# read-only: exact courtyard rect (rot 0, relative to origin) + pad offsets per footprint
import sys, json, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); MM=1e6; out={}
for fp in b.GetFootprints():
    o=fp.GetPosition(); cy=fp.GetCourtyard(pcbnew.F_Cu)
    bb=cy.BBox() if cy.OutlineCount() else fp.GetBoundingBox(False,False)
    pads={}
    for p in fp.Pads():
        if not p.GetNumber(): continue
        q=p.GetPosition(); pads.setdefault(p.GetNumber(), [(q.x-o.x)/MM,(q.y-o.y)/MM, p.GetNetname()])
    out[fp.GetReference()]=dict(x0=(bb.GetLeft()-o.x)/MM, x1=(bb.GetRight()-o.x)/MM, y0=(bb.GetTop()-o.y)/MM, y1=(bb.GetBottom()-o.y)/MM, pads=pads)
json.dump(out, open(sys.argv[2],'w'), indent=0)
