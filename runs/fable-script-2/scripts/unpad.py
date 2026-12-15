# Freerouting ignores (attach off) and drops signal vias into SMD pads: move those in small passives' pads out beside the pad
# (F.Cu stub + a jog on the inner layers the via served). A via with no DRC-safe spot nearby stays where it is (reported).
import pcbnew, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from shapely.ops import unary_union
b = load(); o = Obst(b)
skip = {net(b, n).GetNetCode() for n in ("GND", "VIN", "VDD_HOST_1V8")}
bbox = lambda p: box(*rel(pcbnew.VECTOR2I(p.GetBoundingBox().GetLeft(), p.GetBoundingBox().GetTop())), *rel(pcbnew.VECTOR2I(p.GetBoundingBox().GetRight(), p.GetBoundingBox().GetBottom())))
padg = unary_union([bbox(p) for fp in b.GetFootprints() for p in fp.Pads() if p.IsOnLayer(pcbnew.F_Cu)])
LN = {v: k for k, v in L.items()}
moved = kept = 0
for fp in b.GetFootprints():
    if fp.GetReference()[0] not in "CRL": continue
    cx, cy = rel(fp.GetPosition())
    for p in fp.Pads():
        g = bbox(p)
        for v in [t for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T and t.GetNetCode() not in skip and g.contains(Point(*rel(t.GetPosition())))]:
            x0, y0 = rel(v.GetPosition()); nc = v.GetNetCode()
            ls = {t.GetLayer() for t in b.GetTracks() if t.Type() != pcbnew.PCB_VIA_T and t.GetNetCode() == nc
                  and min(math.dist(rel(t.GetStart()), (x0, y0)), math.dist(rel(t.GetEnd()), (x0, y0))) < 0.002} - {pcbnew.F_Cu}
            pa = math.atan2(y0 - cy, x0 - cx)       # try away from the part body first
            for d, k in [(d, k) for d in (0.5, 0.6, 0.7, 0.85, 1.0) for k in sorted(range(16), key=lambda k: min(k, 16 - k))]:
                x, y = round(x0 + d * math.cos(pa + k * math.pi / 8), 3), round(y0 + d * math.sin(pa + k * math.pi / 8), 3)
                if (o.via_ok(x, y, nc) and padg.distance(Point(x, y)) >= 0.2 and o.seg_ok((x0, y0), (x, y), 0.127, "F.Cu", nc)
                        and all(o.seg_ok((x0, y0), (x, y), 0.127, LN[l], nc) for l in ls)):
                    b.Remove(v); o.add_via(p.GetNet(), x, y)
                    for l in [pcbnew.F_Cu] + sorted(ls): o.add_track(p.GetNet(), [(x0, y0), (x, y)], 0.127, LN[l])
                    moved += 1
                    break
            else:
                kept += 1; print("still in pad:", fp.GetReference(), p.GetNumber(), p.GetNetname())
print("vias moved out of pads", moved, "kept", kept)
snap(b, "route", f"autorouted vias moved out of SMD pads ({moved} moved, {kept} left)")
save(b)
