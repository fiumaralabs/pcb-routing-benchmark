import pcbnew, sys, json
b = pcbnew.LoadBoard(sys.argv[1])
MM = pcbnew.ToMM
out = {}
for fp in sorted(b.GetFootprints(), key=lambda f: f.GetReference()):
    pos = fp.GetPosition()
    cy = fp.GetCourtyard(pcbnew.F_CrtYd)
    cb = cy.BBox() if cy.OutlineCount() else None
    pads = []
    for p in fp.Pads():
        pp = p.GetPosition()
        pads.append(dict(n=p.GetNumber(), net=p.GetNetname(), x=round(MM(pp.x - pos.x), 4), y=round(MM(pp.y - pos.y), 4),
                         w=round(MM(p.GetSize(pcbnew.F_Cu).x), 4), h=round(MM(p.GetSize(pcbnew.F_Cu).y), 4),
                         shape=p.ShowPadShape(pcbnew.F_Cu), attr=p.ShowPadAttr(), drill=round(MM(p.GetDrillSize().x), 3),
                         layers=[b.GetLayerName(l) for l in p.GetLayerSet().CuStack()]))
    out[fp.GetReference()] = dict(val=fp.GetValue(), fpid=str(fp.GetFPID().GetUniStringLibItemName()),
        x=MM(pos.x), y=MM(pos.y), rot=fp.GetOrientationDegrees(), dnp=fp.IsDNP(),
        cy=[round(MM(cb.GetLeft() - pos.x), 3), round(MM(cb.GetTop() - pos.y), 3), round(MM(cb.GetRight() - pos.x), 3), round(MM(cb.GetBottom() - pos.y), 3)] if cb else None,
        pads=pads)
json.dump(out, open(sys.argv[2], 'w'), indent=0)
for r, d in out.items():
    c = d['cy']
    print(r, d['val'], d['fpid'], 'cy', c, 'size', (round(c[2]-c[0],2), round(c[3]-c[1],2)) if c else None, 'npads', len(d['pads']), 'DNP' if d['dnp'] else '')
print('layers', [b.GetLayerName(l) for l in b.GetEnabledLayers().CuStack()])
print('nets', b.GetNetCount())
ds = b.GetDesignSettings()
print('thickness', MM(ds.GetBoardThickness()))
