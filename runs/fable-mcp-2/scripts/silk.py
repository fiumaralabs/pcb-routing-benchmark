# read-only: which refs to hide (passives) and free spots for the IC/connector refs that still collide
# ponytail: bbox-vs-bbox search on a 0.25 mm grid, horizontal text only
import pcbnew, re, math, sys
b = pcbnew.LoadBoard('out/c1.kicad_pcb'); mm = pcbnew.ToMM
box = lambda bb, m=0: (mm(bb.GetLeft()) - m, mm(bb.GetTop()) - m, mm(bb.GetRight()) + m, mm(bb.GetBottom()) + m)
hit = lambda a, c: a[0] < c[2] and c[0] < a[2] and a[1] < c[3] and c[1] < a[3]
keep = [f for f in b.GetFootprints() if re.match(r'(U|J|Y)\d', f.GetReference())]
print('HIDE', ' '.join(sorted(f.GetReference() for f in b.GetFootprints() if f not in keep)))
obs = []
for f in b.GetFootprints():
    obs += [box(p.GetBoundingBox(), .2) for p in f.Pads()]
    obs += [box(g.GetBoundingBox(), .15) for g in f.GraphicalItems() if g.GetLayer() == pcbnew.F_SilkS]
    if f.GetReference() != 'J20': obs.append(box(f.GetCourtyard(pcbnew.F_CrtYd).BBox()))
refbox = {f.GetReference(): box(f.Reference().GetBoundingBox(), .1) for f in keep}
for r in sys.argv[1:]:
    f = b.FindFootprintByReference(r); t = box(f.Reference().GetBoundingBox()); w, h = sorted((t[2] - t[0], t[3] - t[1]), reverse=True)
    c = (mm(f.GetPosition().x), mm(f.GetPosition().y)); best = None
    for i in range(int(33 / .25)):
        for j in range(int(31 / .25)):
            x, y = 83.5 + i * .25, 84.5 + j * .25; bb = (x - w / 2, y - h / 2, x + w / 2, y + h / 2)
            if bb[0] < 85 or bb[1] < 86 or bb[2] > 115 or bb[3] > 114: continue      # stay inside the J20 pad ring
            if any(hit(bb, o) for o in obs) or any(hit(bb, o) for k, o in refbox.items() if k != r): continue
            d = math.dist((x, y), c)
            if not best or d < best[0]: best = (round(d, 2), x, y)
    print(r, 'text', round(w, 2), round(h, 2), 'now', [round(v, 2) for v in t], 'fp', c, '->', best)
    if best: refbox[r] = (best[1] - w / 2 - .1, best[2] - h / 2 - .1, best[1] + w / 2 + .1, best[2] + h / 2 + .1)
