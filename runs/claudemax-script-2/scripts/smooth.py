"""RDP-simplify the A* staircase of one net, layer by layer (chain interior points only)."""
import sys, math, collections
sys.path.insert(0, '/benchmark/runs/claudemax-script-2/scripts')
from common import *
src, net, dst = sys.argv[1:4]
EPS = 0.06
b = pcbnew.LoadBoard(src)
N = b.FindNet(net)
key = lambda v: (round(pcbnew.ToMM(v.x), 3), round(pcbnew.ToMM(v.y), 3))
def rdp(pts):
    if len(pts) < 3:
        return pts
    (x0, y0), (x1, y1) = pts[0], pts[-1]
    L = math.hypot(x1 - x0, y1 - y0) or 1e-9
    d = [abs((x1 - x0)*(y0 - y) - (x0 - x)*(y1 - y0))/L for x, y in pts[1:-1]]
    i = max(range(len(d)), key=d.__getitem__)
    if d[i] <= EPS:
        return [pts[0], pts[-1]]
    return rdp(pts[:i + 2])[:-1] + rdp(pts[i + 1:])
changed = 0
for layer in (pcbnew.F_Cu, pcbnew.In4_Cu):   # B.Cu jogs keep a via clearance; leave them
    segs = [t for t in b.GetTracks() if t.Type() == pcbnew.PCB_TRACE_T and t.GetNetCode() == N.GetNetCode() and t.GetLayer() == layer]
    adj = collections.defaultdict(list)
    for t in segs:
        a, c = key(t.GetStart()), key(t.GetEnd())
        adj[a].append((c, t)); adj[c].append((a, t))
    used = set()
    for start in [p for p in adj if len(adj[p]) != 2]:
        for nxt, t in adj[start]:
            if id(t) in used:
                continue
            chain, ts, cur, tt = [start], [t], nxt, t
            used.add(id(t))
            while len(adj[cur]) == 2:
                chain.append(cur)
                (n1, t1), (n2, t2) = adj[cur]
                n, tt = (n2, t2) if t1 is tt else (n1, t1)
                if id(tt) in used:
                    break
                used.add(id(tt)); ts.append(tt); cur = n
            chain.append(cur)
            simp = rdp(chain)
            if len(simp) < len(chain):
                w = ts[0].GetWidth()
                for x in ts:
                    b.Delete(x)
                for (x0, y0), (x1, y1) in zip(simp, simp[1:]):
                    s = pcbnew.PCB_TRACK(b)
                    s.SetStart(pcbnew.VECTOR2I(MM(x0), MM(y0))); s.SetEnd(pcbnew.VECTOR2I(MM(x1), MM(y1)))
                    s.SetWidth(w); s.SetLayer(layer); s.SetNet(N); b.Add(s)
                changed += len(chain) - len(simp)
print('points removed', changed)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(dst, b)
