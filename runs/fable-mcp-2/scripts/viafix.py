# checking only: propose shifted positions for vias with hole_clearance errors; prints old uuid + new xy
import pcbnew, math, json, sys
b = pcbnew.LoadBoard('out/c1.kicad_pcb'); mm = pcbnew.ToMM
T = [t for t in b.GetTracks()]
def dseg(p, a, c):
    vx, vy = c[0]-a[0], c[1]-a[1]; L = vx*vx+vy*vy
    u = 0 if L == 0 else max(0, min(1, ((p[0]-a[0])*vx+(p[1]-a[1])*vy)/L))
    q = (a[0]+u*vx, a[1]+u*vy); return math.dist(p, q), q
def clear(p, net, skip):
    """min (copper gap of a 0.3 via, hole gap of a 0.15 hole) vs other-net tracks/vias/pads on any layer"""
    g = h = 9
    for t in T:
        if t.GetNetname() == net or t.m_Uuid.AsString() == skip: continue
        a = (mm(t.GetStart().x), mm(t.GetStart().y)); c = (mm(t.GetEnd().x), mm(t.GetEnd().y)); w = mm(t.GetWidth()) / 2
        d = dseg(p, a, c)[0] - w
        g = min(g, d - .15); h = min(h, d - .075)
    for f in b.GetFootprints():
        for pd in f.Pads():
            if pd.GetNetname() == net: continue
            bb = pd.GetBoundingBox(); l, r, tp, bt = mm(bb.GetLeft()), mm(bb.GetRight()), mm(bb.GetTop()), mm(bb.GetBottom())
            d = math.hypot(max(l-p[0], 0, p[0]-r), max(tp-p[1], 0, p[1]-bt))
            g = min(g, d - .15); h = min(h, d - .075)
    return round(g, 3), round(h, 3)
if __name__ == '__main__':
    d = json.load(open('logs/drc_t.json')); by = {t.m_Uuid.AsString(): t for t in T}; seen = {}
    for v in d['violations']:
        if v['type'] != 'hole_clearance': continue
        tr, vi = by[v['items'][0]['uuid']], by[v['items'][1]['uuid']]
        seen.setdefault(vi.m_Uuid.AsString(), []).append(tr)
    for u, trs in seen.items():
        vi = by[u]; p = (mm(vi.GetPosition().x), mm(vi.GetPosition().y)); best = None
        for k in range(24):
            for rad in (.06, .1, .14, .2):
                q = (round(p[0] + rad*math.cos(k*math.pi/12), 3), round(p[1] + rad*math.sin(k*math.pi/12), 3))
                g, h = clear(q, vi.GetNetname(), u)
                if g >= .12 and h >= .225 and (best is None or rad < best[0]): best = (rad, q, g, h)
        print(vi.GetNetname(), p, u, '->', best)
