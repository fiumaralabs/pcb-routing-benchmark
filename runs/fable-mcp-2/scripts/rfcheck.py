# read-only: per RF50 net, coplanar gap to the F.Cu GND pour and solidity of the In1 GND reference under it
import pcbnew, math
b = pcbnew.LoadBoard('out/c1.kicad_pcb'); mm = pcbnew.ToMM; fm = pcbnew.FromMM; V = pcbnew.VECTOR2I
fill = {}
for z in b.Zones():
    if z.GetNetname() == 'GND':
        for l in z.GetLayerSet().Seq(): fill[b.GetLayerName(l)] = z.GetFilledPolysList(l)
inside = lambda L, x, y: fill[L].Contains(V(fm(x), fm(y)))
gv = [(mm(t.GetStart().x), mm(t.GetStart().y)) for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T and t.GetNetname() == 'GND']
for n, ni in sorted(b.GetNetsByName().items(), key=lambda kv: str(kv[0])):
    if 'RF50' not in ni.GetNetClassName(): continue
    gaps, ref, tot, near = [], 0, 0, 9
    for t in b.GetTracks():
        if t.GetNetname() != str(n) or t.Type() == pcbnew.PCB_VIA_T: continue
        a, c, w = (mm(t.GetStart().x), mm(t.GetStart().y)), (mm(t.GetEnd().x), mm(t.GetEnd().y)), mm(t.GetWidth())
        d = math.dist(a, c)
        if d < 1e-6: continue
        ux, uy = (c[0] - a[0]) / d, (c[1] - a[1]) / d
        for i in range(int(d / .05) + 1):
            x, y = a[0] + ux * i * .05, a[1] + uy * i * .05
            near = min(near, min(math.dist((x, y), q) for q in gv))
            for s in (1, -1):
                # ponytail: 0.01 mm lateral scan with Contains() instead of a polygon distance query
                g = next((k / 100 for k in range(5, 80) if inside('F.Cu', x - s * uy * (w / 2 + k / 100), y + s * ux * (w / 2 + k / 100))), None)
                gaps.append(g)
            for off in (-.4, -.2, 0, .2, .4):
                tot += 1; ref += inside('In1.Cu', x - uy * off, y + ux * off)
    g = [x for x in gaps if x is not None]
    print(f'{str(n):32s} gap min/median/max {min(g):.2f}/{sorted(g)[len(g)//2]:.2f}/{max(g):.2f} mm  (no pour within 0.8: {gaps.count(None)}/{len(gaps)})  In1 GND under: {ref}/{tot}  nearest GND via {near:.2f} mm')
