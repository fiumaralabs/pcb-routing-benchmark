# read-only: find via spots near pads whose F.Cu stub is clean (local item prefilter for speed).
# usage: find.py NET PX PY RADIUS [NET PX PY RADIUS ...]
import chklib
from chklib import *
ALL = list(chklib.items)
args = sys.argv[1:]
for k in range(0, len(args), 4):
    net = args[k]; px, py, R = map(float, args[k+1:k+4])
    def near(it):
        g = it[2]; x0, y0 = g[0], g[1]
        x1, y1 = (g[2], g[3]) if it[1] in ("pad", "trk") else (g[0], g[1])
        return min(x0, x1) < px + R + 1.5 and max(x0, x1) > px - R - 1.5 and min(y0, y1) < py + R + 1.5 and max(y0, y1) > py - R - 1.5
    chklib.items[:] = [it for it in ALL if near(it)]
    res = []; n = int(R / 0.05)
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            x, y = px + i * 0.05, py + j * 0.05; d = math.hypot(x - px, y - py)
            if d > R or d < 0.25: continue
            if check("via", set(CU), (x, y), net, 0.15): continue
            if check("seg", {"F.Cu"}, (px, py, x, y), net, 0.05): continue
            res.append((round(d, 2), round(x, 2), round(y, 2)))
    res.sort(); print(net[-16:], (px, py), "->", res[:10])
    chklib.items[:] = ALL
