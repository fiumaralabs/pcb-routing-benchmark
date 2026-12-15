"""GND follow-up. The U.FL footprints carry an F.Cu keep-out (no tracks / vias / pour) whose border is flush with the
outer edges of their shield pads, so those pads are tied by the F.Cu pour abutting them at the border: drop the
stubs/vias DRC flagged inside the keep-outs, add GND vias just outside each keep-out next to the shield pads, and
thermal vias in the nRF exposed pad."""
import pcbnew, json
from lib import *
from maze import *

ids = {i['uuid'] for v in json.load(open(f'{W}/logs/drc4.json'))['violations'] if v['type'] == 'items_not_allowed' for i in v['items']}
b = pcbnew.LoadBoard(OUT)
n = 0
for t in list(b.GetTracks()):
    if t.m_Uuid.AsString() in ids:
        b.RemoveNative(t); n += 1
b.Save(OUT)
b = pcbnew.LoadBoard(OUT)                              # fresh board: SWIG track lists misbehave after removals
fill(b); frame(b, 'route', f'GND: removed {n} stubs/vias inside the U.FL keep-outs (the pour ties the shield pads at the keep-out border)')
print('after removal', stats(b), flush=True)

zf = next(z for z in b.Zones() if z.GetZoneName() == 'GND_F')
its = collect(b)
viab, vb_ep = build(its, 'GND', 0.125)[1], build(its, 'GND', 0.125, pad_via=True)[1]


def stitch(x, y, vb, need_pour=True):
    """GND via at the grid node nearest (x, y) if it is legal on every layer (and lands inside the F.Cu pour)"""
    i, j = node(x, y)
    if not (0 <= i < NX and 0 <= j < NY) or vb[j * NX + i]:
        return 0
    x, y = X0 + i * G, Y0 + j * G
    if need_pour and not all(zf.HitTestFilledArea(pcbnew.F_Cu, V(x + dx, y + dy)) for dx, dy in ((0, 0), (.2, 0), (-.2, 0), (0, .2), (0, -.2))):
        return 0
    via(b, 'GND', x, y)
    for m in (viab, vb_ep):
        mark_seg(m, x, y, x, y, 0.5 + MARG)
    return 1


box = lambda bb: (MM(bb.GetLeft()) - CX, MM(bb.GetTop()) - CY, MM(bb.GetRight()) - CX, MM(bb.GetBottom()) - CY)
for ref in ('J1', 'J2', 'J10'):
    f = b.FindFootprintByReference(ref)
    kl, kt, kr, kb = box(list(f.Zones())[0].GetBoundingBox())
    n = 0
    for p in f.Pads():
        if p.GetNetname() == 'GND' and p.IsOnLayer(pcbnew.F_Cu):
            l, t, r, bt = box(p.GetBoundingBox())
            cx, cy = (l + r) / 2, (t + bt) / 2
            cand = [(kl - 0.45, cy + d) for d in (0, 0.5, -0.5) if abs(l - kl) < 0.01] + [(kr + 0.45, cy + d) for d in (0, 0.5, -0.5) if abs(r - kr) < 0.01] \
                 + [(cx + d, kt - 0.45) for d in (0, 0.3, -0.3) if abs(t - kt) < 0.01] + [(cx + d, kb + 0.45) for d in (0, 0.3, -0.3) if abs(bt - kb) < 0.01]
            n += any(stitch(x, y, viab) for x, y in cand)
    fill(b); frame(b, 'route', f'GND: {n} via(s) just outside the {ref} keep-out at the shield pads')

ep = max((p for p in b.FindFootprintByReference('U5').Pads() if p.GetNetname() == 'GND'),
         key=lambda p: p.GetBoundingBox().GetWidth() * p.GetBoundingBox().GetHeight())
ex, ey = MM(ep.GetPosition().x) - CX, MM(ep.GetPosition().y) - CY
n = sum(any(stitch(ex + dx + ox, ey + dy + oy, vb_ep, False) for ox, oy in ((0, 0), (.3, 0), (-.3, 0), (0, .3), (0, -.3)))
        for dx in (-1.3, 0, 1.3) for dy in (-1.3, 0, 1.3))
fill(b); frame(b, 'route', f'GND: {n} thermal vias in the U5 exposed pad')
print(stats(b))
