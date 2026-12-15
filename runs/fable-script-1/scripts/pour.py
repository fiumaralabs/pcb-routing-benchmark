"""GND finishing: vias at the U.FL shield pads, F.Cu + B.Cu GND pours (0.15 mm gap = the CPW gap), a via fence along
the RF50 lines, thermal vias in the nRF exposed pad and sparse stitching of the pours to the In1 plane."""
import pcbnew, math
from lib import *
from maze import *

b = pcbnew.LoadBoard(OUT)
X, Y = BW / 2, BH / 2
its = collect(b)
trk, viab = build(its, 'GND', 0.125)[:2]

for ref in ('J1', 'J2', 'J10'):
    n = sum(gnd_via(b, MM(p.GetPosition().x) - CX, MM(p.GetPosition().y) - CY, (trk, viab))
            for p in b.FindFootprintByReference(ref).Pads() if p.GetNetname() == 'GND')
    fill(b); frame(b, 'route', f'GND: {n} via(s) at the {ref} U.FL shield pads')

zf = zone(b, 'GND', 'F.Cu', rect(-X, -Y, X, Y), clearance=0.15, min_w=0.15, name='GND_F')
fill(b); frame(b, 'pour', 'F.Cu GND pour (0.15 mm gap = coplanar ground beside the RF50 lines)')
zone(b, 'GND', 'B.Cu', rect(-X, -Y, X, Y), clearance=0.15, min_w=0.15, name='GND_B')
fill(b); frame(b, 'pour', 'B.Cu GND pour')


def stitch(x, y, vb=viab, need_pour=True):
    """GND via at the grid node nearest (x, y) if it is legal on every layer and lands inside the F.Cu pour"""
    i, j = node(x, y)
    if not (0 <= i < NX and 0 <= j < NY) or vb[j * NX + i]:
        return 0
    x, y = X0 + i * G, Y0 + j * G
    if need_pour and not all(zf.HitTestFilledArea(pcbnew.F_Cu, V(x + dx, y + dy)) for dx, dy in ((0, 0), (.2, 0), (-.2, 0), (0, .2), (0, -.2))):
        return 0
    via(b, 'GND', x, y)
    for m in (viab, vb):
        mark_seg(m, x, y, x, y, 0.5 + MARG)
    return 1


for net in RF_NETS:                                   # fence: both sides of every RF segment, ~1.5 mm pitch
    n = 0
    for t in list(b.GetTracks()):
        if t.GetNetname() == net:
            (x1, y1), (x2, y2) = [(MM(q.x) - CX, MM(q.y) - CY) for q in (t.GetStart(), t.GetEnd())]
            ln = math.hypot(x2 - x1, y2 - y1)
            k = max(1, round(ln / 1.5))
            for s in range(k):
                f = (s + 0.5) / k
                for sg in (1, -1):
                    n += any(stitch(x1 + f * (x2 - x1) - sg * d * (y2 - y1) / ln, y1 + f * (y2 - y1) + sg * d * (x2 - x1) / ln)
                             for d in (0.8, 1.05, 1.3))
    fill(b); frame(b, 'route', f'GND via fence along {net.split("/")[-1]}: {n} vias')

ep = max((p for p in b.FindFootprintByReference('U5').Pads() if p.GetNetname() == 'GND'),
         key=lambda p: p.GetBoundingBox().GetWidth() * p.GetBoundingBox().GetHeight())
ex, ey = MM(ep.GetPosition().x) - CX, MM(ep.GetPosition().y) - CY
vb_ep = build(its, 'GND', 0.125, pad_via=True)[1]
for v in b.GetTracks():                               # vias added above are not in `its`
    if v.Type() == pcbnew.PCB_VIA_T and v.GetNetname() == 'GND':
        mark_seg(vb_ep, MM(v.GetPosition().x) - CX, MM(v.GetPosition().y) - CY, MM(v.GetPosition().x) - CX, MM(v.GetPosition().y) - CY, 0.5 + MARG)
n = sum(stitch(ex + dx, ey + dy, vb_ep, False) for dx in (-1.3, 0, 1.3) for dy in (-1.3, 0, 1.3))
fill(b); frame(b, 'route', f'GND: {n} thermal vias in the U5 exposed pad')

n = 0
for gy in range(-14, 15, 4):                          # sparse stitching, 4 mm grid
    for gx in range(-14, 15, 4):
        n += any(stitch(gx + dx, gy + dy) for dx, dy in ((0, 0), (.6, 0), (-.6, 0), (0, .6), (0, -.6), (.6, .6), (-.6, -.6)))
fill(b); frame(b, 'pour', f'GND stitching F.Cu/B.Cu pours to In1: {n} vias')
print(stats(b))
