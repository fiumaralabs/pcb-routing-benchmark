# read-only clearance checker for planned vias/segments.
# usage: chk.py NET 'via x y' 'seg LAYER x1 y1 x2 y2 w' ...   (reports min clearance per item)
import sys, math, pcbnew
B = "/benchmark/runs/claudemax-mcp-2/out/c1.kicad_pcb"
b = pcbnew.LoadBoard(B); MM = 1e6
CU = ["F.Cu", "In1.Cu", "In2.Cu", "In3.Cu", "In4.Cu", "B.Cu"]
items = []  # (layers set, kind, geom, net, extra)
for fp in b.GetFootprints():
    for p in fp.Pads():
        bb = p.GetBoundingBox(); lays = {l for l in CU if p.IsOnLayer(b.GetLayerID(l))}
        items.append((lays, "pad", (bb.GetLeft()/MM, bb.GetTop()/MM, bb.GetRight()/MM, bb.GetBottom()/MM), p.GetNetname(), "%s.%s" % (fp.GetReference(), p.GetNumber())))
        if p.GetDrillSize().x > 0:
            items.append((set(CU), "hole", (p.GetPosition().x/MM, p.GetPosition().y/MM, p.GetDrillSize().x/MM/2), p.GetNetname(), "%s.%s" % (fp.GetReference(), p.GetNumber())))
for t in b.GetTracks():
    if t.Type() == pcbnew.PCB_VIA_T:
        q = t.GetPosition(); items.append((set(CU), "via", (q.x/MM, q.y/MM, t.GetWidth(pcbnew.F_Cu)/MM/2, t.GetDrillValue()/MM/2), t.GetNetname(), ""))
    else:
        s, e = t.GetStart(), t.GetEnd()
        items.append(({b.GetLayerName(t.GetLayer())}, "trk", (s.x/MM, s.y/MM, e.x/MM, e.y/MM, t.GetWidth()/MM/2), t.GetNetname(), ""))
def pt_seg(px, py, ax, ay, bx, by):
    dx, dy = bx-ax, by-ay; L = dx*dx+dy*dy
    t = 0 if L == 0 else max(0, min(1, ((px-ax)*dx+(py-ay)*dy)/L))
    return math.hypot(px-(ax+t*dx), py-(ay+t*dy))
def seg_seg(a, b_):
    (ax, ay, bx, by), (cx, cy, dx, dy) = a, b_
    def inter(p1, p2, p3, p4):
        d = (p2[0]-p1[0])*(p4[1]-p3[1]) - (p2[1]-p1[1])*(p4[0]-p3[0])
        if d == 0: return False
        t = ((p3[0]-p1[0])*(p4[1]-p3[1]) - (p3[1]-p1[1])*(p4[0]-p3[0]))/d
        u = ((p3[0]-p1[0])*(p2[1]-p1[1]) - (p3[1]-p1[1])*(p2[0]-p1[0]))/d
        return 0 <= t <= 1 and 0 <= u <= 1
    if inter((ax, ay), (bx, by), (cx, cy), (dx, dy)): return 0.0
    return min(pt_seg(ax, ay, cx, cy, dx, dy), pt_seg(bx, by, cx, cy, dx, dy), pt_seg(cx, cy, ax, ay, bx, by), pt_seg(dx, dy, ax, ay, bx, by))
def seg_rect(s, r):
    x0, y0, x1, y1 = r; ax, ay, bx, by = s
    if (x0 <= ax <= x1 and y0 <= ay <= y1) or (x0 <= bx <= x1 and y0 <= by <= y1): return 0.0
    edges = [(x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)]
    return min(seg_seg(s, e) for e in edges)
def check(kind, layers, geom, net, w):
    worst = []
    for lays, k, g, n, ref in items:
        if n == net or not (lays & layers): continue
        if kind == "via":
            x, y = geom; seg = (x, y, x, y)
        else:
            seg = geom
        if k == "pad": d = seg_rect(seg, g) - w
        elif k == "trk": d = seg_seg(seg, g[:4]) - w - g[4]
        elif k == "via":
            d = pt_seg(g[0], g[1], *seg) - w - g[2]
            dh = pt_seg(g[0], g[1], *seg) - w - g[3]
            if kind != "via" and dh < 0.2: worst.append((round(dh - 0.2, 3), "HOLEv", n[-22:], ref, [round(v, 2) for v in g[:4]]))
        elif k == "hole": d = pt_seg(g[0], g[1], *seg) - w - g[2]
        else: continue
        need = 0.2 if k == "hole" else (0.15 if ("RF" in n or "ANT" in n or "MATCH" in n or "UFL" in n) else 0.1)
        if kind == "via" and k in ("pad", "trk", "via"):  # hole clearance of the new via's drill
            dd = d + w - 0.075; need_h = 0.2
            if dd < need_h: worst.append((round(dd - need_h, 3), "HOLE", k, n[-22:], ref, [round(v, 2) for v in g[:4]]))
        if d < need: worst.append((round(d - need, 3), k, n[-22:], ref, [round(v, 2) for v in g[:4]]))
    return sorted(worst)[:4]
