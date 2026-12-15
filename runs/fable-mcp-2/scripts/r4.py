# planning/checking only (reads the board, prints MCP ops): escapes for the 5 connections Freerouting left open.
# via-in-pad on the stuck U5 pins, then In4 (empty layer: only vias/PTH pads are obstacles) with a small grid A*.
# ponytail: 0.1 mm grid A* with turn penalty, no rip-up; fine for 5 nets on an empty layer
import pcbnew, math, heapq
b = pcbnew.LoadBoard('out/c1.kicad_pcb'); mm = pcbnew.ToMM
STEP, X0, Y0, NX, NY = .1, 83.5, 84.5, 331, 311
P = '/Host and flash/'; C = '/Carrier pads/'
NEWVIA = {'/GPIO5': (113.3, 98.5), P + 'FLASH_MISO': (113.25, 99.3), P + 'FLASH_CS': (113.42, 99.7),
          C + 'CARRIER_SPI_MISO': (109.1, 101.8), C + 'CARRIER_SPI_MOSI': (111.5, 101.5)}
VIA2 = {P + 'FLASH_MISO': (107.7, 110.0)}
DEST = {P + 'FLASH_CS': (109.056, 108.307), P + 'FLASH_MISO': (107.7, 110.0), C + 'CARRIER_SPI_MOSI': (103.7, 114.9),
        C + 'CARRIER_SPI_MISO': (98.6, 114.9), '/GPIO5': (84.2, 105.7)}
MOVE = ((113.149, 101.666), (113.149, 97.38))            # B.Cu HOST_MODEM_RESET run under the U5 pads -> shifted to x=112.9
JOG = [(113.149, 101.666), (112.9, 101.417), (112.9, 97.629), (113.149, 97.38)]
RST = '/Modem interface/HOST_MODEM_RESET'

def dseg(p, a, c):
    vx, vy = c[0] - a[0], c[1] - a[1]; L = vx * vx + vy * vy
    u = 0 if L == 0 else max(0, min(1, ((p[0] - a[0]) * vx + (p[1] - a[1]) * vy) / L))
    return math.dist(p, (a[0] + u * vx, a[1] + u * vy))
tracks, vias, pads, moved = [], [], [], None
for t in b.GetTracks():
    s, e = (mm(t.GetStart().x), mm(t.GetStart().y)), (mm(t.GetEnd().x), mm(t.GetEnd().y))
    if t.Type() == pcbnew.PCB_VIA_T: vias.append((s, t.GetNetname()))
    elif t.GetLayerName() == 'B.Cu' and all(math.dist(p, q) < .002 for p, q in zip((s, e), MOVE)): moved = t.m_Uuid.AsString()
    else: tracks.append((t.GetLayerName(), s, e, mm(t.GetWidth()), t.GetNetname()))
for f in b.GetFootprints():
    for p in f.Pads():
        if not p.GetNumber(): continue
        bb = p.GetBoundingBox()
        pads.append(((mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())), p.GetNetname(),
                     [l for l in ('F.Cu', 'In2.Cu', 'In4.Cu', 'B.Cu') if p.IsOnLayer(b.GetLayerID(l))], f.GetReference() + '.' + p.GetNumber()))
rd = lambda p, r: math.hypot(max(r[0] - p[0], 0, p[0] - r[2]), max(r[1] - p[1], 0, p[1] - r[3]))
new_tr = [('B.Cu', a, c, .1, RST) for a, c in zip(JOG, JOG[1:])]
new_vias = [(p, n) for n, p in NEWVIA.items()] + [(p, n) for n, p in VIA2.items()]

def check_via(p, net):
    """(copper gap, hole gap) of a 0.3/0.15 via at p vs other-net copper on every layer"""
    g = 9
    for l, a, c, w, n in tracks + new_tr:
        if n != net: g = min(g, dseg(p, a, c) - w / 2)
    for r, n, ls, name in pads:
        if n != net: g = min(g, rd(p, r))
    for q, n in vias + new_vias:
        if n != net: g = min(g, math.dist(p, q) - .15)
    return round(g - .15, 3), round(g - .075, 3)
def check_seg(layer, a, c, w, net):
    """(copper gap, hole gap) of a new segment vs other-net copper on its layer and all drills"""
    g = h = 9; n_ = max(1, int(math.dist(a, c) / .02))
    for i in range(n_ + 1):
        p = (a[0] + (c[0] - a[0]) * i / n_, a[1] + (c[1] - a[1]) * i / n_)
        for l, s, e, w2, n in tracks + new_tr:
            if n != net and l == layer: g = min(g, dseg(p, s, e) - w2 / 2 - w / 2)
        for r, n, ls, name in pads:
            if n != net and layer in ls: g = min(g, rd(p, r) - w / 2)
        for q, n in vias + new_vias:
            if n != net: g = min(g, math.dist(p, q) - .15 - w / 2); h = min(h, math.dist(p, q) - .075 - w / 2)
    return round(g, 3), round(h, 3)

D = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
ij = lambda p: (round((p[0] - X0) / STEP), round((p[1] - Y0) / STEP)); xy = lambda c: (round(X0 + c[0] * STEP, 3), round(Y0 + c[1] * STEP, 3))
def astar(s, e, bl):
    h = lambda i, j: (lambda dx, dy: dx + dy - .5858 * min(dx, dy))(abs(i - e[0]), abs(j - e[1]))
    pq = [(h(*s), 0, s[0], s[1], -1)]; best = {(s[0], s[1], -1): 0}; prev = {}
    while pq:
        f_, g, i, j, d = heapq.heappop(pq)
        if (i, j) == e: break
        if best.get((i, j, d), 1e9) < g: continue
        for k, (dx, dy) in enumerate(D):
            a, c = i + dx, j + dy
            if not (4 <= a <= NX - 5 and 4 <= c <= NY - 5) or (a, c) in bl: continue
            if dx and dy and ((a, j) in bl or (i, c) in bl): continue
            ng = g + (1.4142 if dx and dy else 1) + (0 if d in (k, -1) else 3 if (k - d) % 8 in (1, 7) else 9)
            if ng < best.get((a, c, k), 1e9):
                best[(a, c, k)] = ng; prev[(a, c, k)] = (i, j, d); heapq.heappush(pq, (ng + h(a, c), ng, a, c, k))
    else: return None
    path = [(i, j)]; st = (i, j, d)
    while st in prev: st = prev[st]; path.append(st[:2])
    return path[::-1]
def disc(bl, c, r):
    n = int(r / STEP) + 1
    for dx in range(-n, n + 1):
        for dy in range(-n, n + 1):
            if math.hypot(dx, dy) * STEP < r: bl.add((c[0] + dx, c[1] + dy))

if __name__ == '__main__':
    print('moved track', moved)
    for a, c in zip(JOG, JOG[1:]): print('jog', a, c, check_seg('B.Cu', a, c, .1, RST))
    for p, n in new_vias: print('via', n, p, check_via(p, n))
    print('stub', check_seg('F.Cu', (107.7, 110.0), (108.5, 110.0), .15, P + 'FLASH_MISO'))
    routed = set(); ops = []
    for net, dst in DEST.items():
        bl = set(routed)
        for q, n in vias + new_vias:
            if n != net: disc(bl, ij(q), .36)
        for r, n, ls, name in pads:
            if n != net and 'In4.Cu' in ls:
                for i in range(ij((r[0] - .18, 0))[0], ij((r[2] + .18, 0))[0] + 1):
                    for j in range(ij((0, r[1] - .18))[1], ij((0, r[3] + .18))[1] + 1): bl.add((i, j))
        path = astar(ij(NEWVIA[net]), ij(dst), bl)
        if not path: print('FAILED', net); continue
        for c in path: disc(routed, c, .26)
        pts = [path[0]] + [p for o, p, q in zip(path, path[1:], path[2:]) if (p[0] - o[0], p[1] - o[1]) != (q[0] - p[0], q[1] - p[1])] + [path[-1]]
        pts = [NEWVIA[net]] + list(map(xy, pts[1:-1])) + [dst]          # exact via / pad ends
        segs = list(zip(pts, pts[1:]))
        print(net, 'len', round(sum(math.dist(a, c) for a, c in segs), 1), 'segs', len(segs), 'min gaps', min(check_seg('In4.Cu', a, c, .127, net) for a, c in segs))
        new_tr += [('In4.Cu', a, c, .127, net) for a, c in segs]
        ops += [(net, a, c) for a, c in segs]
    for net, a, c in ops: print('t', net, a, c)
    # F.Cu GND pour islands with no GND via / PTH pad inside -> propose a via site in each
    F = pcbnew.F_Cu; V = pcbnew.VECTOR2I; fm = pcbnew.FromMM
    anch = [V(fm(q[0]), fm(q[1])) for q, n in vias if n == 'GND'] + [p.GetPosition() for f in b.GetFootprints() for p in f.Pads() if p.GetNetname() == 'GND' and p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH]
    for z in b.Zones():
        if z.GetNetname() != 'GND' or not z.IsOnLayer(F): continue
        ps = z.GetFilledPolysList(F)
        for i in range(ps.OutlineCount()):
            o = ps.Outline(i)
            if any(o.PointInside(a) for a in anch): continue
            bb = o.BBox(); x1, y1, x2, y2 = mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())
            inpads = [name for r, n, ls, name in pads if n == 'GND' and o.PointInside(V(fm((r[0] + r[2]) / 2), fm((r[1] + r[3]) / 2)))]
            best = max(((check_via((x1 + .05 * i_, y1 + .05 * j_), 'GND'), (round(x1 + .05 * i_, 3), round(y1 + .05 * j_, 3)))
                        for i_ in range(int((x2 - x1) / .05) + 1) for j_ in range(int((y2 - y1) / .05) + 1)
                        if o.PointInside(V(fm(x1 + .05 * i_), fm(y1 + .05 * j_)))), default=None)
            print('island', i, 'bbox', round(x1, 2), round(y1, 2), round(x2, 2), round(y2, 2), 'area', round(o.Area() / 1e12, 3), 'pads', inpads, 'best via', best)
