"""The one runnable check of the hard requirements on the final board (DRC itself is drc.json)."""
import pcbnew
from lib import *

b = pcbnew.LoadBoard(OUT)
j20 = b.FindFootprintByReference('J20')
box = lambda bb: (MM(bb.GetLeft()) - CX, MM(bb.GetTop()) - CY, MM(bb.GetRight()) - CX, MM(bb.GetBottom()) - CY)
l = t = -1e9; r = bt = 1e9                              # keep-in = 0.5 mm inside the castellation pads' inner edges
for p in j20.Pads():
    x0, y0, x1, y1 = box(p.GetBoundingBox())
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    if min(BW / 2 - abs(cx), BH / 2 - abs(cy)) > 1.5:
        continue                                        # centre GND lands, not castellations
    if abs(abs(cx) - BW / 2) < abs(abs(cy) - BH / 2):   # pad on the left/right edge
        l, r = (max(l, x1), r) if cx < 0 else (l, min(r, x0))
    else:
        t, bt = (max(t, y1), bt) if cy < 0 else (t, min(bt, y0))
keep = (l + 0.5, t + 0.5, r - 0.5, bt - 0.5)
worst = (9, '')
for f in b.GetFootprints():
    assert not f.IsFlipped(), f.GetReference()          # all parts on top
    if f is j20 or f.GetReference() == 'J20':
        continue
    for bb in [p.GetBoundingBox() for p in f.Pads()] + [f.GetCourtyard(pcbnew.F_CrtYd).BBox()]:
        x0, y0, x1, y1 = box(bb)
        if x1 - x0 > 50:
            continue                                    # empty courtyard
        worst = min(worst, (min(x0 - keep[0], y0 - keep[1], keep[2] - x1, keep[3] - y1), f.GetReference()))
assert len(b.GetFootprints()) == 78 and len(list(j20.Pads())) >= 56
for n in RF_NETS:
    tr = [x for x in b.GetTracks() if x.GetNetname() == n]
    assert tr and all(x.Type() != pcbnew.PCB_VIA_T and x.GetLayerName() == 'F.Cu' and abs(MM(x.GetWidth()) - 0.199) < 1e-6 for x in tr), n
bb = b.GetBoardEdgesBoundingBox()
print('keep-in rect', [round(k, 3) for k in keep], 'smallest part margin to it: %.3f mm (%s)' % worst)
print('outline bbox', MM(bb.GetWidth()), MM(bb.GetHeight()), '| RF nets: F.Cu, 0.199 mm, no vias | 78 footprints on top')
assert worst[0] >= -1e-6, worst
