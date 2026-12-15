# Give every F.Cu GND pour island that has pads but no via its own via down to the In1 plane, then refill.
import pcbnew, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from zones import fill
from shapely.geometry import Polygon
from shapely.ops import unary_union
import numpy as np
b = load()
for rnd in range(4):
    o = Obst(b); gc = net(b, "GND").GetNetCode()
    z = next(z for z in b.Zones() if z.GetZoneName() == "GND_F")
    ps = z.GetFilledPolysList(pcbnew.F_Cu)
    gv = [Point(x, y) for x, y, n in o.vias if n == gc]
    gp = []
    for fp in b.GetFootprints():
        for p in fp.Pads():
            if p.GetNetCode() == gc and p.IsOnLayer(pcbnew.F_Cu):
                bb = p.GetBoundingBox(); x0, y0 = rel(pcbnew.VECTOR2I(bb.GetLeft(), bb.GetTop())); x1, y1 = rel(pcbnew.VECTOR2I(bb.GetRight(), bb.GetBottom()))
                gp.append((fp.GetReference(), p, box(x0, y0, x1, y1)))
    ring = lambda c: [rel(c.CPoint(j)) for j in range(c.PointCount())]
    added = 0
    for i in range(ps.OutlineCount()):
        isl = Polygon(ring(ps.Outline(i)), [ring(ps.Hole(i, h)) for h in range(ps.HoleCount(i))])
        if any(isl.distance(v) < 0.1 for v in gv): continue
        pads = [(r, p, g) for r, p, g in gp if isl.intersects(g)]
        if not pads or any(p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH for r, p, g in pads): continue
        core = isl.buffer(-0.16)
        x0, y0, x1, y1 = isl.bounds
        tgt = pads[0][2].centroid
        allpads = unary_union([g for r, p, g in gp])
        # prefer a spot beside the pad (no via-in-pad on small passives); in-pad only if the island has no other room
        cands = sorted(((allpads.distance(Point(x, y)) < 0.2, Point(x, y).distance(tgt), float(x), float(y))
                        for x in np.arange(x0, x1, 0.05) for y in np.arange(y0, y1, 0.05) if core.contains(Point(x, y))))
        for inpad, d, x, y in cands:
            if o.via_ok(round(x, 3), round(y, 3), gc):
                o.add_via("GND", round(x, 3), round(y, 3)); added += 1
                print("island via", [r + "." + p.GetNumber() for r, p, g in pads][:4], round(x, 2), round(y, 2), "d", round(d, 2), "IN-PAD" if inpad else "")
                break
        else:
            r = o.fan(pads[0][0], pads[0][1], w=0.15)
            print("island fan", pads[0][0], pads[0][1].GetNumber(), r); added += r is not None
    if not added: break
    fill(b)
    snap(b, "route", f"GND island vias (round {rnd + 1}: {added})")
save(b)
