"""More ground vias in the exposed pads (the nRF's EP is its RF ground): scan each EP for sites that are legal on
every layer, at least 1 mm apart."""
import pcbnew
from lib import *
from maze import *

b = pcbnew.LoadBoard(OUT)
vb = build(collect(b), 'GND', 0.125, pad_via=True)[1]
tot = 0
for ref in ('U5', 'U8'):
    gp = [p.GetBoundingBox() for p in b.FindFootprintByReference(ref).Pads() if p.GetNetname() == 'GND' and p.IsOnLayer(pcbnew.F_Cu)]
    bb = max(gp, key=lambda q: q.GetWidth() * q.GetHeight()) if gp else None
    if not bb or MM(min(bb.GetWidth(), bb.GetHeight())) < 1.5:
        continue                                       # no grounded exposed pad
    l, t, r, bt = MM(bb.GetLeft()) - CX, MM(bb.GetTop()) - CY, MM(bb.GetRight()) - CX, MM(bb.GetBottom()) - CY
    n, y = 0, t + 0.35
    while y <= bt - 0.35:
        x = l + 0.35
        while x <= r - 0.35:
            i, j = node(x, y)
            if not vb[j * NX + i]:
                gx, gy = X0 + i * G, Y0 + j * G
                via(b, 'GND', gx, gy); n += 1
                mark_seg(vb, gx, gy, gx, gy, 1.0)      # spacing between the thermal vias
            x += 0.25
        y += 0.25
    print(ref, 'EP vias added', n)
    tot += n
fill(b); frame(b, 'route', f'GND: {tot} more vias in the exposed pads (U5 RF ground)')
print(stats(b))
