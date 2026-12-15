# read-only: dump footprint pads (relative to footprint origin at rot 0) + courtyards + nets
import pcbnew, sys, json
b = pcbnew.LoadBoard(sys.argv[1])
mm = pcbnew.ToMM
out = {}
for fp in b.GetFootprints():
    ref = fp.GetReference()
    o = fp.GetPosition()
    pads = []
    for p in fp.Pads():
        pp = p.GetPosition()
        pads.append(dict(n=p.GetNumber(), net=p.GetNetname(), x=round(mm(pp.x - o.x), 4), y=round(mm(pp.y - o.y), 4),
                         w=round(mm(p.GetSize(pcbnew.F_Cu).x), 3), h=round(mm(p.GetSize(pcbnew.F_Cu).y), 3),
                         layers=[b.GetLayerName(l) for l in p.GetLayerSet().Seq()],
                         drill=round(mm(p.GetDrillSize().x), 3), shape=p.GetShape(pcbnew.F_Cu), attr=p.GetAttribute()))
    cy = fp.GetCourtyard(pcbnew.F_CrtYd)
    if cy.OutlineCount():
        bb = cy.BBox()
        cyd = [round(mm(bb.GetX() - o.x), 3), round(mm(bb.GetY() - o.y), 3), round(mm(bb.GetRight() - o.x), 3), round(mm(bb.GetBottom() - o.y), 3)]
    else:
        cyd = None
    out[ref] = dict(fpid=fp.GetFPIDAsString(), value=fp.GetValue(), rot=fp.GetOrientationDegrees(), dnp=fp.IsDNP(), court=cyd, pads=pads)
json.dump(out, open(sys.argv[2], 'w'), indent=1)
nets = {}
for ref, d in out.items():
    for p in d['pads']:
        if p['net']:
            nets.setdefault(p['net'], []).append(f"{ref}.{p['n']}")
json.dump(nets, open(sys.argv[3], 'w'), indent=1)
print(len(out), 'footprints', len(nets), 'nets')
