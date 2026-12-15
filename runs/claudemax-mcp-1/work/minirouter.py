# Read-only grid A* router: finds a DRC-clean path for one connection on the saved board and
# prints the segments/vias as JSON. The board itself is changed only through the MCP tools.
# usage: minirouter.py BOARD NET x0 y0 L0 x1 y1 L1 [bbox x0 y0 x1 y1] [width]
import sys, json, math, heapq
import numpy as np
import pcbnew

B, NET = sys.argv[1], sys.argv[2]
sx, sy, sl, ex, ey, el = float(sys.argv[3]), float(sys.argv[4]), sys.argv[5], float(sys.argv[6]), float(sys.argv[7]), sys.argv[8]
bx0, by0, bx1, by1 = map(float, sys.argv[9:13]) if len(sys.argv) > 12 else (83.5, 84.5, 116.5, 115.5)
TW = float(sys.argv[13]) if len(sys.argv) > 13 else 0.1
LAYERS = ['F.Cu', 'In2.Cu', 'In3.Cu', 'B.Cu']
G = 0.025                      # grid step (mm)
CLR, HCLR, RFCLR, EDGE = 0.1, 0.2, 0.15, 0.25
VR, VH = 0.15, 0.075           # via copper / hole radius
mm = pcbnew.ToMM
b = pcbnew.LoadBoard(B)
nx, ny = int(round((bx1 - bx0) / G)) + 1, int(round((by1 - by0) / G)) + 1
xs = bx0 + np.arange(nx) * G
ys = by0 + np.arange(ny) * G
X, Y = np.meshgrid(xs, ys, indexing='ij')
lid = {n: b.GetLayerID(n) for n in LAYERS}
block = {n: np.zeros((nx, ny), bool) for n in LAYERS}     # track centreline forbidden
vblock = np.zeros((nx, ny), bool)                         # via centre forbidden

def mark_seg(arr, x1, y1, x2, y2, r):
    i0 = max(0, int((min(x1, x2) - r - bx0) / G) - 1); i1 = min(nx, int((max(x1, x2) + r - bx0) / G) + 2)
    j0 = max(0, int((min(y1, y2) - r - by0) / G) - 1); j1 = min(ny, int((max(y1, y2) + r - by0) / G) + 2)
    if i0 >= i1 or j0 >= j1: return
    px, py = X[i0:i1, j0:j1], Y[i0:i1, j0:j1]
    dx, dy = x2 - x1, y2 - y1; L = dx * dx + dy * dy
    t = np.zeros_like(px) if L == 0 else np.clip(((px - x1) * dx + (py - y1) * dy) / L, 0, 1)
    d = np.hypot(px - x1 - t * dx, py - y1 - t * dy)
    arr[i0:i1, j0:j1] |= d < r

def mark_rect(arr, x0, y0, x1, y1, r):
    i0 = max(0, int((x0 - r - bx0) / G) - 1); i1 = min(nx, int((x1 + r - bx0) / G) + 2)
    j0 = max(0, int((y0 - r - by0) / G) - 1); j1 = min(ny, int((y1 + r - by0) / G) + 2)
    if i0 >= i1 or j0 >= j1: return
    px, py = X[i0:i1, j0:j1], Y[i0:i1, j0:j1]
    dx = np.maximum(np.maximum(x0 - px, 0), px - x1); dy = np.maximum(np.maximum(y0 - py, 0), py - y1)
    arr[i0:i1, j0:j1] |= np.hypot(dx, dy) < r

def isrf(item):
    try: return 'RF' in item.GetNetClassName()
    except Exception: return False

for t in b.GetTracks():
    same = t.GetNetname() == NET
    if t.GetClass() == 'PCB_VIA':
        x, y = mm(t.GetPosition().x), mm(t.GetPosition().y); r = mm(t.GetWidth(pcbnew.F_Cu)) / 2; h = mm(t.GetDrillValue()) / 2
        if same: continue
        for n in LAYERS: mark_seg(block[n], x, y, x, y, max(r + CLR, h + HCLR) + TW / 2)
        mark_seg(vblock, x, y, x, y, max(r + CLR + VR, h + HCLR + VR, VH + HCLR + r) + 0.001)
    else:
        if same: continue
        ln = b.GetLayerName(t.GetLayer())
        x1, y1, x2, y2 = mm(t.GetStart().x), mm(t.GetStart().y), mm(t.GetEnd().x), mm(t.GetEnd().y)
        w = mm(t.GetWidth()) / 2; c = RFCLR if isrf(t) else CLR
        if ln in block: mark_seg(block[ln], x1, y1, x2, y2, w + c + TW / 2)
        mark_seg(vblock, x1, y1, x2, y2, max(w + c + VR, w + HCLR + VH)) if ln in LAYERS else None
for fp in b.GetFootprints():
    for p in fp.Pads():
        same = p.GetNetname() == NET and NET != ''
        c = RFCLR if isrf(p) else CLR
        hole = mm(p.GetDrillSize().x) / 2
        px_, py_ = mm(p.GetPosition().x), mm(p.GetPosition().y)
        for n in LAYERS:
            if not p.IsOnLayer(lid[n]): continue
            if same: continue
            bb = p.GetBoundingBox()
            mark_rect(block[n], mm(bb.GetX()), mm(bb.GetY()), mm(bb.GetRight()), mm(bb.GetBottom()), c + TW / 2)
        if not same and any(p.IsOnLayer(lid[n]) for n in LAYERS):
            bb = p.GetBoundingBox()
            mark_rect(vblock, mm(bb.GetX()), mm(bb.GetY()), mm(bb.GetRight()), mm(bb.GetBottom()), max(c + VR, HCLR + VH) + 0.001)
        if hole > 0:
            for n in LAYERS: mark_seg(block[n], px_, py_, px_, py_, hole + HCLR + TW / 2)
            mark_seg(vblock, px_, py_, px_, py_, max(hole + HCLR + VR, hole + VH + 0.2) + 0.001)
        if same and p.IsOnLayer(lid['F.Cu']):          # no via-in-pad
            bb = p.GetBoundingBox()
            mark_rect(vblock, mm(bb.GetX()), mm(bb.GetY()), mm(bb.GetRight()), mm(bb.GetBottom()), VR)
    # keepout rule areas inside footprints (U.FL): tracks & vias not allowed on their layer
    for z in fp.Zones():
        if not z.GetIsRuleArea(): continue
        o = z.Outline(); pts = [(mm(o.CVertex(k).x), mm(o.CVertex(k).y)) for k in range(o.TotalVertices())]
        xs_ = [q[0] for q in pts]; ys_ = [q[1] for q in pts]
        for n in LAYERS:
            if z.IsOnLayer(lid[n]) and z.GetDoNotAllowTracks(): mark_rect(block[n], min(xs_), min(ys_), max(xs_), max(ys_), TW / 2)
        if z.GetDoNotAllowVias(): mark_rect(vblock, min(xs_), min(ys_), max(xs_), max(ys_), VR)
# board edge
edge = (X < 83.5 + EDGE + TW / 2) | (X > 116.5 - EDGE - TW / 2) | (Y < 84.5 + EDGE + TW / 2) | (Y > 115.5 - EDGE - TW / 2)
for n in LAYERS: block[n] |= edge
vblock |= (X < 83.5 + EDGE + VR) | (X > 116.5 - EDGE - VR) | (Y < 84.5 + EDGE + VR) | (Y > 115.5 - EDGE - VR)

def cell(x, y): return int(round((x - bx0) / G)), int(round((y - by0) / G))
si, sj = cell(sx, sy); ei, ej = cell(ex, ey)
for n in LAYERS:                      # let the endpoints breathe (they sit on own-net copper)
    for (ci, cj) in ((si, sj), (ei, ej)):
        block[n][max(0, ci - 2):ci + 3, max(0, cj - 2):cj + 3] = False
L = {n: k for k, n in enumerate(LAYERS)}
start, goal = (L[sl], si, sj), (L[el], ei, ej)
VIA_COST = 40
moves = [(1, 0, 1), (-1, 0, 1), (0, 1, 1), (0, -1, 1), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)]
def h(n): return math.hypot(n[1] - ei, n[2] - ej)
openq = [(h(start), 0.0, start, None, None)]
came, cost = {}, {start: 0.0}
found = None
while openq:
    f, g, cur, prev, pdir = heapq.heappop(openq)
    if cur in came: continue
    came[cur] = (prev, pdir)
    if cur == goal: found = cur; break
    l, i, j = cur
    for (di, dj, c) in moves:
        ni, nj = i + di, j + dj
        if 0 <= ni < nx and 0 <= nj < ny and not block[LAYERS[l]][ni, nj]:
            nb = (l, ni, nj); turn = 0.3 if pdir not in (None, (di, dj)) else 0
            ng = g + c + turn
            if ng < cost.get(nb, 1e18): cost[nb] = ng; heapq.heappush(openq, (ng + h(nb), ng, nb, cur, (di, dj)))
    if not vblock[i, j]:
        for l2 in range(len(LAYERS)):
            if l2 != l and not block[LAYERS[l2]][i, j]:
                nb = (l2, i, j); ng = g + VIA_COST
                if ng < cost.get(nb, 1e18): cost[nb] = ng; heapq.heappush(openq, (ng + h(nb), ng, nb, cur, None))
if not found:
    from collections import Counter
    cnt = Counter(LAYERS[c[0]] for c in came)
    best = min(came, key=lambda c: math.hypot(c[1]-ei, c[2]-ej))
    vok = sum(1 for c in came if not vblock[c[1], c[2]])
    print(json.dumps({'ok': False, 'expanded': dict(cnt), 'via_ok_cells': vok, 'closest': [LAYERS[best[0]], round(bx0+best[1]*G,3), round(by0+best[2]*G,3)]})); sys.exit(0)
path = []
n = found
while n: path.append(n); n = came[n][0]
path.reverse()
segs, vias = [], []
k = 0
pts = [(LAYERS[p[0]], round(bx0 + p[1] * G, 4), round(by0 + p[2] * G, 4)) for p in path]
# split by layer, emit simplified polylines
cur = [pts[0]]
for p in pts[1:]:
    if p[0] != cur[-1][0]:
        vias.append((p[1], p[2])); segs.append(cur); cur = [p]
    else: cur.append(p)
segs.append(cur)
out = []
for s in segs:
    if len(s) < 2: continue
    simp = [s[0]]
    for a in range(1, len(s) - 1):
        d1 = (s[a][1] - simp[-1][1], s[a][2] - simp[-1][2]); d2 = (s[a + 1][1] - s[a][1], s[a + 1][2] - s[a][2])
        if abs(d1[0] * d2[1] - d1[1] * d2[0]) > 1e-9: simp.append(s[a])
    simp.append(s[-1])
    for a in range(len(simp) - 1):
        out.append({'layer': simp[a][0], 'x0': simp[a][1], 'y0': simp[a][2], 'x1': simp[a + 1][1], 'y1': simp[a + 1][2]})
print(json.dumps({'ok': True, 'segments': out, 'vias': vias, 'length': round(sum(math.hypot(o['x1'] - o['x0'], o['y1'] - o['y0']) for o in out), 2)}))
