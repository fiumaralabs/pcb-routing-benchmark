"""Tiny grid maze router for what the autorouter left open (leftover nets, GND stitching vias).
ponytail: pure-python A* on a 0.05 mm grid, pads as inflated rectangles (conservative); fine for a handful of
          connections, swap for a real router if the leftovers ever grow."""
import pcbnew, sys, heapq, math
from lib import *

G, MARG = 0.05, 0.03
X0, Y0 = -BW / 2, -BH / 2
NX, NY = round(BW / G) + 1, round(BH / G) + 1
NN = NX * NY
LY = ['F.Cu', 'In2.Cu', 'In4.Cu', 'B.Cu']
MOVES = [(1, 0, 1), (-1, 0, 1), (0, 1, 1), (0, -1, 1), (1, 1, 1.4142), (1, -1, 1.4142), (-1, 1, 1.4142), (-1, -1, 1.4142)]


def node(x, y):
    return round((x - X0) / G), round((y - Y0) / G)


def collect(b):
    """copper primitives of the board: (kind, net, layers, geometry in board-centre mm, rippable)"""
    out = []
    for t in b.GetTracks():
        n = t.GetNetname()
        rip = not t.IsLocked() and n not in RF_NETS and n not in ('GND', 'VIN', 'VDD_HOST_1V8')
        if t.Type() == pcbnew.PCB_VIA_T:
            p = t.GetPosition()
            out.append(('via', n, LY, (MM(p.x) - CX, MM(p.y) - CY, MM(t.GetFrontWidth()) / 2, MM(t.GetDrillValue()) / 2), rip))
        elif t.GetLayerName() in LY:
            s, e = t.GetStart(), t.GetEnd()
            out.append(('seg', n, [t.GetLayerName()], (MM(s.x) - CX, MM(s.y) - CY, MM(e.x) - CX, MM(e.y) - CY, MM(t.GetWidth()) / 2), rip))
    for p in b.GetPads():
        bb = p.GetBoundingBox()
        ls = [l for l in LY if p.IsOnLayer(L[l])]
        if ls:                                       # paste-only aperture pads are not copper
            out.append(('pad', p.GetNetname(), ls,
                        (MM(bb.GetLeft()) - CX, MM(bb.GetTop()) - CY, MM(bb.GetRight()) - CX, MM(bb.GetBottom()) - CY), False))
    return out


def mark_rect(m, x0, y0, x1, y1, d, v=1):
    i0, j0 = max(0, math.ceil((x0 - d - X0) / G)), max(0, math.ceil((y0 - d - Y0) / G))
    i1, j1 = min(NX - 1, math.floor((x1 + d - X0) / G)), min(NY - 1, math.floor((y1 + d - Y0) / G))
    if i1 >= i0:
        row = bytes([v]) * (i1 - i0 + 1)
        for j in range(j0, j1 + 1):
            m[j * NX + i0: j * NX + i1 + 1] = row


def mark_seg(m, x1, y1, x2, y2, d, v=1):
    i0, j0 = max(0, math.ceil((min(x1, x2) - d - X0) / G)), max(0, math.ceil((min(y1, y2) - d - Y0) / G))
    i1, j1 = min(NX - 1, math.floor((max(x1, x2) + d - X0) / G)), min(NY - 1, math.floor((max(y1, y2) + d - Y0) / G))
    dx, dy = x2 - x1, y2 - y1
    l2, d2 = dx * dx + dy * dy, d * d
    for j in range(j0, j1 + 1):
        py = Y0 + j * G - y1
        for i in range(i0, i1 + 1):
            px = X0 + i * G - x1
            t = 0 if l2 == 0 else max(0, min(1, (px * dx + py * dy) / l2))
            ex, ey = px - t * dx, py - t * dy
            if ex * ex + ey * ey < d2:
                m[j * NX + i] = v


def build(its, net, hw, pad_via=False, soft=False):
    """trk[layer][cell]!=0: a `net` track centre (half width hw) may not be there; viab[cell]!=0: no via centre there.
    Clearances: 0.1 copper (0.15 + keep-away around RF), 0.2 from any drill wall, 0.25 from the board edge.
    soft=True: rippable foreign tracks/vias go to separate maps holding a net id (for rip-up decisions)."""
    trk, strk = {l: bytearray(NN) for l in LY}, {l: bytearray(NN) for l in LY}
    viab, sviab, ids = bytearray(NN), bytearray(NN), {}
    for m, e in [(trk[l], 0.25 + hw + MARG) for l in LY] + [(viab, 0.25 + 0.15 + MARG)]:
        for r in ((X0, Y0, -X0, Y0), (X0, -Y0, -X0, -Y0), (X0, Y0, X0, -Y0), (-X0, Y0, -X0, -Y0)):
            mark_rect(m, *r, e)
    for kind, n, ls, g, rip in its:
        own, rf = n == net, n in RF_NETS
        sf = soft and rip
        T, Vb, v = (strk, sviab, ids.setdefault(n, len(ids) % 250 + 1)) if sf else (trk, viab, 1)
        if kind == 'seg' and not own:
            for l in ls:
                mark_seg(T[l], *g[:4], g[4] + (0.45 if rf else 0.1) + hw + MARG, v)
            mark_seg(Vb, *g[:4], g[4] + (0.6 if rf else 0.275) + MARG, v)
        elif kind == 'via':
            x, y, r, dr = g
            if not own:
                for l in LY:
                    mark_seg(T[l], x, y, x, y, max(r + 0.1, dr + 0.2) + hw + MARG, v)
            mark_seg(Vb, x, y, x, y, (max(r + 0.25, dr + 0.35) if not own else 0.5) + MARG, v)   # own: hole-to-hole
        elif kind == 'pad':
            if not own:
                for l in ls:
                    mark_rect(trk[l], *g, (0.25 if rf else 0.1) + hw + MARG)
            if not (own and pad_via):                 # normally no via in/at pads; pad_via = last-resort via-in-own-pad
                mark_rect(viab, *g, (0.18 if own else 0.275) + (0.015 if pad_via else MARG))
    return trk, viab, strk, sviab, {v: k for k, v in ids.items()}


def search(trk, viab, starts, is_target, goal, via_cost=40, limit=900000, soft=None, pen=30):
    gi, gj = goal
    best, prev, heap, n = {}, {}, [], 0
    for k in starts:
        best[k] = 0
        heapq.heappush(heap, (0, 0, k))
    while heap and n < limit:
        f, g, k = heapq.heappop(heap)
        if best[k] < g:
            continue
        n += 1
        l, c = divmod(k, NN)
        if is_target(l, c):
            path = [k]
            while path[-1] in prev:
                path.append(prev[path[-1]])
            return path[::-1]
        j, i = divmod(c, NX)
        m = trk[LY[l]]
        nxt = [(l * NN + (j + dj) * NX + i + di, w) for di, dj, w in MOVES
               if 0 <= i + di < NX and 0 <= j + dj < NY and not m[(j + dj) * NX + i + di]]
        if not viab[c]:
            nxt += [(l2 * NN + c, via_cost + (10 * pen if soft and soft[1][c] else 0)) for l2 in range(4) if l2 != l]
        for kk, w in nxt:
            ng = g + w + (pen if soft and soft[0][LY[kk // NN]][kk % NN] else 0)
            if ng < best.get(kk, 1e18):
                best[kk], prev[kk] = ng, k
                jj, ii = divmod(kk % NN, NX)
                dx, dy = abs(ii - gi), abs(jj - gj)
                heapq.heappush(heap, (ng + max(dx, dy) + 0.4142 * min(dx, dy), ng, kk))
    return None


def emit(b, net, path, w, first=None, last=None):
    """path of node ids -> tracks (collinear runs merged) + vias; first/last = exact anchor points"""
    pts = [(k // NN, X0 + (k % NN % NX) * G, Y0 + (k % NN // NX) * G) for k in path]
    if first:
        pts.insert(0, (pts[0][0], *first))
    if last:
        pts.append((pts[-1][0], *last))
    run, nv = [pts[0][1:]], 0
    for a, c in zip(pts, pts[1:]):
        if a[0] != c[0]:
            track(b, net, run, w, LY[a[0]], lock=False)
            via(b, net, a[1], a[2]); nv += 1
            run = [c[1:]]
        else:
            if len(run) >= 2 and abs((run[-1][0] - run[-2][0]) * (c[2] - run[-1][1]) - (run[-1][1] - run[-2][1]) * (c[1] - run[-1][0])) < 1e-9:
                run[-1] = c[1:]
            else:
                run.append(c[1:])
    track(b, net, run, w, LY[pts[-1][0]], lock=False)
    return nv


def anchor(b, ref, num):
    """exact end point for a pad: its centre, or 0.6 mm inboard for the castellated J20 pads (centre is on the edge)"""
    x, y, p = pad(b, ref, num)
    if ref == 'J20':
        x, y = (x - math.copysign(0.6, x), y) if abs(abs(x) - BW / 2) < 0.01 else (x, y - math.copysign(0.6, y))
    return x, y, p


def attempt(b, a, z, w=0.127, pad_via=False, soft=False):
    """connect pad a=(ref, num) to pad z or to any existing copper of the same net (start pad must be bare).
    soft=True: do not route, return the names of rippable nets a minimum-conflict path would cross."""
    ax, ay, pa = anchor(b, *a)
    zx, zy, pz = anchor(b, *z)
    net = pa.GetNetname()
    its = collect(b)
    trk, viab, strk, sviab, names = build(its, net, w / 2, pad_via, soft)
    tg = {}
    for kind, n, ls, g, _ in its:                    # own copper = targets
        if n != net:
            continue
        if kind == 'seg':
            ln = math.hypot(g[2] - g[0], g[3] - g[1])
            for s in range(int(ln / (G / 2)) + 1):
                t = min(1.0, s * (G / 2) / ln) if ln else 0
                x, y = g[0] + t * (g[2] - g[0]), g[1] + t * (g[3] - g[1])
                i, j = node(x, y)
                tg[LY.index(ls[0]) * NN + j * NX + i] = (x, y)
        elif kind == 'via':
            i, j = node(g[0], g[1])
            for l in range(4):
                tg[l * NN + j * NX + i] = (g[0], g[1])
    i, j = node(zx, zy)
    for l in LY:
        if pz.IsOnLayer(L[l]):
            tg[LY.index(l) * NN + j * NX + i] = (zx, zy)
    i, j = node(ax, ay)
    starts = [LY.index(l) * NN + j * NX + i for l in LY if pa.IsOnLayer(L[l])]
    path = search(trk, viab, starts, lambda l, c: (l * NN + c) in tg, node(zx, zy), soft=(strk, sviab) if soft else None)
    if soft:
        if not path:
            return None
        hit = {strk[LY[k // NN]][k % NN] for k in path} | {sviab[k % NN] for k, k2 in zip(path, path[1:]) if k // NN != k2 // NN}
        return {names[v] for v in hit if v}
    if not path:
        return False
    nv = emit(b, net, path, w, (ax, ay), tg[path[-1]])
    print('routed', net.split('/')[-1], a, '->', z, 'len', len(path), 'vias', nv, '(via-in-pad allowed)' if pad_via else '', flush=True)
    return True


def rip(b, nets):
    for t in list(b.GetTracks()):
        if t.GetNetname() in nets and not t.IsLocked():
            b.RemoveNative(t)
    b.Save(OUT)
    return pcbnew.LoadBoard(OUT)                     # fresh board: SWIG track lists misbehave after removals


def solve(b, a, z, depth=0):
    """route a -> z; if impossible rip the cheapest blockers, route, then re-route what was ripped"""
    name = f'{a[0]}.{a[1]} -> {z[0]}.{z[1]} ({pad(b, *a)[2].GetNetname().split("/")[-1]})'
    for k in range(3):
        if attempt(b, a, z) or attempt(b, a, z, pad_via=True):
            fill(b)
            frame(b, 'route', 'maze router: ' + name)
            return b
        crossed = attempt(b, a, z, pad_via=True, soft=True) if depth < 3 else None
        print('blocked', name, 'rip:', crossed, flush=True)
        if not crossed:
            break
        pads = {n: [(p.GetParentFootprint().GetReference(), p.GetNumber()) for p in b.GetPads() if p.GetNetname() == n] for n in crossed}
        b = rip(b, crossed)
        if attempt(b, a, z) or attempt(b, a, z, pad_via=True):
            fill(b)
            frame(b, 'route', 'maze router (after rip-up): ' + name)
            for n, ps in pads.items():
                for q in ps[1:]:
                    b = solve(b, q, ps[0], depth + 1)
            return b
        for n, ps in pads.items():                   # still blocked: put the ripped nets back first, then retry
            for q in ps[1:]:
                b = solve(b, q, ps[0], depth + 1)
    print('GAVE UP', name, flush=True)
    return b


def gnd_via(b, x, y, maps=None, w=0.25, reach=60):
    """stub + via to the In1 plane from a GND pad/point at (x, y); returns True if placed"""
    trk, viab = maps or build(collect(b), 'GND', w / 2)[:2]
    i, j = node(x, y)
    path = search(trk, viab, [j * NX + i], lambda l, c: l == 0 and not viab[c], (i, j), limit=20000)
    if not path or len(path) > reach:
        return False
    emit(b, 'GND', path, w, (x, y))
    k = path[-1] % NN
    vx, vy = X0 + (k % NX) * G, Y0 + (k // NX) * G
    via(b, 'GND', vx, vy)
    mark_seg(viab, vx, vy, vx, vy, 0.5 + MARG)      # keep later vias off this one
    return True


if __name__ == '__main__':
    b = pcbnew.LoadBoard(OUT)
    if sys.argv[1] == 'sig':
        for j in sys.argv[2:]:
            a, z = (tuple(x.split('.')) for x in j.split('>'))
            b = solve(b, a, z)
        b.Save(OUT)
        print(stats(b))
