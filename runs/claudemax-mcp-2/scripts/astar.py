# read-only grid A* on one copper layer between two points for a given net; prints a simplified polyline.
# usage: astar.py NET LAYER x1 y1 x2 y2 [width=0.1] [extra_block "x0,y0,x1,y1;..."]
import sys, math, heapq
from chklib import items
NET, LAY = sys.argv[1], sys.argv[2]; x1, y1, x2, y2 = map(float, sys.argv[3:7])
w = float(sys.argv[7]) if len(sys.argv) > 7 else 0.1
G = 0.05; X0, Y0, X1, Y1 = 83.5, 84.5, 116.5, 115.5
NX, NY = int((X1 - X0) / G) + 1, int((Y1 - Y0) / G) + 1
blk = bytearray(NX * NY)
def mark_disc(cx, cy, r):
    i0, i1 = max(0, int((cx - r - X0) / G)), min(NX - 1, int((cx + r - X0) / G) + 1)
    j0, j1 = max(0, int((cy - r - Y0) / G)), min(NY - 1, int((cy + r - Y0) / G) + 1)
    for i in range(i0, i1 + 1):
        x = X0 + i * G
        for j in range(j0, j1 + 1):
            y = Y0 + j * G
            if (x - cx) ** 2 + (y - cy) ** 2 <= r * r: blk[j * NX + i] = 1
def mark_rect(a, b_, c, d, m):
    i0, i1 = max(0, int((a - m - X0) / G)), min(NX - 1, int((c + m - X0) / G) + 1)
    j0, j1 = max(0, int((b_ - m - Y0) / G)), min(NY - 1, int((d + m - Y0) / G) + 1)
    for i in range(i0, i1 + 1):
        for j in range(j0, j1 + 1): blk[j * NX + i] = 1
def mark_seg(ax, ay, bx, by, r):
    L = math.hypot(bx - ax, by - ay); n = max(1, int(L / (G / 2)))
    for k in range(n + 1):
        t = k / n; mark_disc(ax + t * (bx - ax), ay + t * (by - ay), r)
half = w / 2
for lays, k, g, n, ref in items:
    if n == NET or LAY not in lays: continue
    if k == "pad": mark_rect(g[0], g[1], g[2], g[3], 0.1 + half)
    elif k == "trk": mark_seg(g[0], g[1], g[2], g[3], g[4] + 0.1 + half)
    elif k == "via": mark_disc(g[0], g[1], max(g[2] + 0.1, g[3] + 0.2) + half)
    elif k == "hole": mark_disc(g[0], g[1], g[2] + 0.2 + half)
m = 0.25 + half  # board edge
for i in range(NX):
    for j in range(NY):
        x, y = X0 + i * G, Y0 + j * G
        if x < X0 + m or x > X1 - m or y < Y0 + m or y > Y1 - m: blk[j * NX + i] = 1
if len(sys.argv) > 8:
    for r in sys.argv[8].split(";"):
        a, b_, c, d = map(float, r.split(",")); mark_rect(a, b_, c, d, 0)
s = (round((x1 - X0) / G), round((y1 - Y0) / G)); e = (round((x2 - X0) / G), round((y2 - Y0) / G))
for p in (s, e):  # clear the endpoints (our own via/pad lands here)
    for di in range(-3, 4):
        for dj in range(-3, 4): blk[(p[1] + dj) * NX + p[0] + di] = 0 if (di * di + dj * dj) <= 4 else blk[(p[1] + dj) * NX + p[0] + di]
D8 = [(1, 0, 1), (-1, 0, 1), (0, 1, 1), (0, -1, 1), (1, 1, 1.4142), (1, -1, 1.4142), (-1, 1, 1.4142), (-1, -1, 1.4142)]
dist = {s: 0}; prev = {}; pq = [(0, s, None)]
while pq:
    f, p, dprev = heapq.heappop(pq)
    if p == e: break
    gcur = dist[p]
    for dx, dy, c in D8:
        q = (p[0] + dx, p[1] + dy)
        if not (0 <= q[0] < NX and 0 <= q[1] < NY) or blk[q[1] * NX + q[0]]: continue
        turn = 0.3 if dprev is not None and dprev != (dx, dy) else 0
        nd = gcur + c + turn
        if nd < dist.get(q, 1e18):
            dist[q] = nd; prev[q] = (p, (dx, dy))
            hh = math.hypot(q[0] - e[0], q[1] - e[1])
            heapq.heappush(pq, (nd + hh, q, (dx, dy)))
if e not in prev: print("NO PATH"); sys.exit(1)
path = [e]; p = e
while p != s: p = prev[p][0]; path.append(p)
path.reverse()
def clear(a, b_):
    n = max(1, int(2 * max(abs(b_[0] - a[0]), abs(b_[1] - a[1]))))
    for k in range(n + 1):
        t = k / n; i = round(a[0] + t * (b_[0] - a[0])); j = round(a[1] + t * (b_[1] - a[1]))
        if blk[j * NX + i]: return False
    return True
def ang_ok(a, b_):  # keep 0/45/90 degree segments only
    dx, dy = abs(b_[0] - a[0]), abs(b_[1] - a[1]); return dx == 0 or dy == 0 or dx == dy
pts = [path[0]]; k = 0
while k < len(path) - 1:
    j = len(path) - 1
    while j > k + 1 and not (ang_ok(path[k], path[j]) and clear(path[k], path[j])): j -= 1
    pts.append(path[j]); k = j
co = [(round(X0 + p[0] * G, 3), round(Y0 + p[1] * G, 3)) for p in pts]
co[0] = (x1, y1); co[-1] = (x2, y2)
L = sum(math.hypot(co[k+1][0]-co[k][0], co[k+1][1]-co[k][1]) for k in range(len(co)-1))
print("PATH len=%.2f n=%d" % (L, len(co) - 1)); print(" ".join("%.3f,%.3f" % c for c in co))
