# Read-only: find via positions (0.3/0.15) clear of other-net copper on all layers.
# usage: viafree.py NET x y [radius_search=1.0] [n=5]   -> prints best free spots nearest (x,y)
import sys, math, pcbnew
B = "/benchmark/runs/claudemax-mcp-1/out2/c1.kicad_pcb"
b = pcbnew.LoadBoard(B); mm = pcbnew.ToMM
import json
Q = json.loads(sys.argv[1])
VR, CLR, RF = 0.15, 0.125, 0.15
def run(net, X, Y, R=0.8, N=4):
    segs, circ, rects = [], [], []
    for t in b.GetTracks():
        same = t.GetNetname() == net
        if t.GetClass() == 'PCB_VIA':
            circ.append((mm(t.GetPosition().x), mm(t.GetPosition().y), mm(t.GetWidth(pcbnew.F_Cu)) / 2, same, 0.075))
        else:
            if same: continue
            w = mm(t.GetWidth()) / 2
            c = (RF if "RF" in t.GetNetClassName() else CLR)
            segs.append((mm(t.GetStart().x), mm(t.GetStart().y), mm(t.GetEnd().x), mm(t.GetEnd().y), w + c))
    for fp in b.GetFootprints():
        for p in fp.Pads():
            if not p.IsOnCopperLayer(): continue
            same = p.GetNetname() == net and net != ''
            bb = p.GetBoundingBox()
            hole = mm(p.GetDrillSize().x) / 2
            c = RF if 'RF' in p.GetNetClassName() else CLR
            rects.append((mm(bb.GetX()), mm(bb.GetY()), mm(bb.GetRight()), mm(bb.GetBottom()), same, c, hole, mm(p.GetPosition().x), mm(p.GetPosition().y)))
    def dseg(px, py, x1, y1, x2, y2):
        dx, dy = x2 - x1, y2 - y1; L = dx * dx + dy * dy
        t = 0 if L == 0 else max(0, min(1, ((px - x1) * dx + (py - y1) * dy) / L))
        return math.hypot(px - x1 - t * dx, py - y1 - t * dy)
    def ok(x, y):
        if not (83.5 + 0.25 + VR <= x <= 116.5 - 0.25 - VR and 84.5 + 0.25 + VR <= y <= 115.5 - 0.25 - VR): return False
        for (x1, y1, x2, y2, m) in segs:
            if dseg(x, y, x1, y1, x2, y2) < VR + m: return False
        for (cx, cy, r, same, hr) in circ:
            d = math.hypot(x - cx, y - cy)
            if same: continue
            if d < 0.075 + hr + 0.2: return False          # hole to hole
            if not same and d < VR + r + CLR: return False
        for (x0, y0, x1, y1, same, c, hole, px, py) in rects:
            dx = max(x0 - x, 0, x - x1); dy = max(y0 - y, 0, y - y1)
            if hole > 0 and math.hypot(x - px, y - py) < 0.075 + hole + 0.2: return False
            if not same and math.hypot(dx, dy) < VR + c: return False
            if same and dx == 0 and dy == 0: return False
        return True
    cands = []
    st = 0.05
    n = int(R / st)
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            x, y = X + i * st, Y + j * st
            if ok(x, y): cands.append((math.hypot(i * st, j * st), round(x, 3), round(y, 3)))
    cands.sort()
    print(net, (X, Y), 'free:', [(c[1], c[2], round(c[0], 2)) for c in cands[:N]])
for q in Q:
    run(*q)
