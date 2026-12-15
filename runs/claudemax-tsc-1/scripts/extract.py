"""Dump footprints, pads (exact geometry) and nets from the input board to JSON."""
import json, sys, re
import pcbnew

board = pcbnew.LoadBoard(sys.argv[1])
TEXT = open(sys.argv[1]).read()
mm = pcbnew.ToMM
out = []
for fp in board.GetFootprints():
    pos = fp.GetPosition()
    pads = []
    for p in fp.Pads():
        # pad geometry relative to footprint origin, footprint at rotation 0
        rel = p.GetPosition() - pos
        sh = p.GetShape(pcbnew.F_Cu) if hasattr(p, 'GetShape') else None
        layers = [board.GetLayerName(l) for l in p.GetLayerSet().Seq()]
        d = dict(
            number=p.GetNumber(), net=p.GetNetname(),
            x=mm(rel.x), y=mm(rel.y),
            w=mm(p.GetSize(pcbnew.F_Cu).x), h=mm(p.GetSize(pcbnew.F_Cu).y),
            shape=p.ShapeType(p.GetShape(pcbnew.F_Cu)) if hasattr(p, 'ShapeType') else str(p.GetShape(pcbnew.F_Cu)),
            shape_id=int(p.GetShape(pcbnew.F_Cu)),
            rr=p.GetRoundRectRadiusRatio(pcbnew.F_Cu),
            orient=p.GetOrientationDegrees(),
            attr=int(p.GetAttribute()),
            drill=mm(p.GetDrillSize().x), drill_y=mm(p.GetDrillSize().y),
            layers=layers,
        )
        if int(p.GetShape(pcbnew.F_Cu)) == 6:
            # custom pad: read its gr_poly primitive (pad-local, unrotated) from the file text
            blk = TEXT[TEXT.index('"Reference" "%s"' % fp.GetReference()):]
            blk = blk[blk.index('(pad "%s" smd custom' % p.GetNumber()):]
            pts = re.search(r'\(pts(.*?\))\s*\)', blk, re.S).group(1)
            d['primitive'] = [[float(a), float(b)] for a, b in re.findall(r'\(xy ([-\d.]+) ([-\d.]+)\)', pts)]
        pads.append(d)
    # courtyard bbox
    cy = fp.GetCourtyard(pcbnew.F_CrtYd)
    if cy.OutlineCount():
        bb = cy.BBox()
        crt = [mm(bb.GetLeft() - pos.x), mm(bb.GetTop() - pos.y), mm(bb.GetRight() - pos.x), mm(bb.GetBottom() - pos.y)]
    else:
        crt = None
    keepouts = []
    for z in fp.Zones():
        if not z.GetIsRuleArea():
            continue
        ol = z.Outline().Outline(0)
        keepouts.append(dict(
            layers=[board.GetLayerName(l) for l in z.GetLayerSet().Seq()],
            tracks=z.GetDoNotAllowTracks(), vias=z.GetDoNotAllowVias(),
            pts=[[mm(ol.CPoint(i).x - pos.x), mm(ol.CPoint(i).y - pos.y)] for i in range(ol.PointCount())]))
    bb = fp.GetBoundingBox(False)
    out.append(dict(
        ref=fp.GetReference(), value=fp.GetValue(), fpid=fp.GetFPIDAsString(),
        layer=board.GetLayerName(fp.GetLayer()), rot=fp.GetOrientationDegrees(),
        x=mm(pos.x), y=mm(pos.y), courtyard=crt,
        bbox=[mm(bb.GetLeft() - pos.x), mm(bb.GetTop() - pos.y), mm(bb.GetRight() - pos.x), mm(bb.GetBottom() - pos.y)],
        keepouts=keepouts,
        dnp=bool(fp.IsDNP()) if hasattr(fp, 'IsDNP') else None,
        pads=pads))
json.dump(out, open(sys.argv[2], 'w'), indent=1)
print(len(out), 'footprints')
