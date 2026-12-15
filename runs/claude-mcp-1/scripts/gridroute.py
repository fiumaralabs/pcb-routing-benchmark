"""Read-only helper: compute a DRC-clean path for one connection; prints MCP-ready segments/vias.
usage: gridroute.py NET "x,y" "x,y" [layers=F.Cu,In2.Cu,In4.Cu,B.Cu] [startlayers] [goallayers]
Never modifies the board; output is applied through the KiCad MCP."""
import pcbnew, sys, math, heapq, os, numpy as np
B = pcbnew.LoadBoard("hardware/c1/c1.kicad_pcb")
NET = sys.argv[1]
def term(a):
    if "." in a and not a[0].isdigit():
        r, n = a.split("."); pd = B.FindFootprintByReference(r).FindPadByNumber(n); q = pd.GetPosition()
        return pcbnew.ToMM(q.x), pcbnew.ToMM(q.y), (None if pd.GetDrillSize().x == 0 else "ALL")
    x, y = map(float, a.split(",")); return x, y, None
sx, sy, sk = term(sys.argv[2]); gx, gy, gk = term(sys.argv[3])
LAY = sys.argv[4].split(",") if len(sys.argv) > 4 else ["F.Cu", "In2.Cu", "In4.Cu", "B.Cu"]
SL = sys.argv[5].split(",") if len(sys.argv) > 5 and sys.argv[5] != "-" else ["F.Cu"]
GL = sys.argv[6].split(",") if len(sys.argv) > 6 and sys.argv[6] != "-" else ["F.Cu"]
if sk == "ALL": SL = LAY
if gk == "ALL": GL = LAY
ALL = ["F.Cu", "In1.Cu", "In2.Cu", "In3.Cu", "In4.Cu", "B.Cu"]
R = 0.025; X0, Y0, X1, Y1 = 83.5, 84.5, 116.5, 115.5
NX, NY = int((X1-X0)/R)+1, int((Y1-Y0)/R)+1
xs = X0 + np.arange(NX)*R; ys = Y0 + np.arange(NY)*R
TW = 0.127; HW = TW/2; SAFE = 0.006
VR = 0.15; HR = 0.075
mm = pcbnew.ToMM
def lid(n): return B.GetLayerID(n)
# per-layer "distance needed" maps: block[l] true where track centre may not go; vblock where via centre may not go
blk = {l: np.zeros((NY, NX), bool) for l in ALL}
vblk = np.zeros((NY, NX), bool)
def win(x0, y0, x1, y1, m):
    i0 = max(0, int((x0-m-X0)/R)); i1 = min(NX, int((x1+m-X0)/R)+2)
    j0 = max(0, int((y0-m-Y0)/R)); j1 = min(NY, int((y1+m-Y0)/R)+2)
    return i0, i1, j0, j1
def mark_seg(arr, ax, ay, bx, by, need):
    i0, i1, j0, j1 = win(min(ax,bx), min(ay,by), max(ax,bx), max(ay,by), need)
    if i0 >= i1 or j0 >= j1: return
    X, Y = np.meshgrid(xs[i0:i1], ys[j0:j1])
    dx, dy = bx-ax, by-ay; L2 = dx*dx+dy*dy
    t = np.clip(((X-ax)*dx+(Y-ay)*dy)/L2, 0, 1) if L2 > 0 else 0
    d = np.hypot(X-(ax+t*dx), Y-(ay+t*dy))
    arr[j0:j1, i0:i1] |= d < need
def mark_box(arr, cx, cy, hw, hh, need):
    i0, i1, j0, j1 = win(cx-hw, cy-hh, cx+hw, cy+hh, need)
    X, Y = np.meshgrid(xs[i0:i1], ys[j0:j1])
    d = np.hypot(np.maximum(abs(X-cx)-hw, 0), np.maximum(abs(Y-cy)-hh, 0))
    arr[j0:j1, i0:i1] |= d < need
def clr(netname):
    return 0.15 if netname in RF else 0.1
RF = {"/Modem and SIM/LTE_ANT", "/GNSS/GNSS_ANT", "/Host and flash/HOST_RF", "/Host and flash/RF_MATCH1", "/Host and flash/RF_MATCH2", "/Host and flash/BLE_UFL"}
myc = 0.1
for t in B.GetTracks():
    n = t.GetNetname()
    if n == NET: continue
    c = max(clr(n), myc)
    if t.GetClass() == "PCB_VIA":
        p = t.GetPosition(); x, y = mm(p.x), mm(p.y); r = mm(t.GetWidth(pcbnew.F_Cu))/2; hr = mm(t.GetDrillValue())/2
        for l in ALL: mark_seg(blk[l], x, y, x, y, max(r+c+HW, hr+0.2+HW)+SAFE)
        mark_seg(vblk, x, y, x, y, max(r+c+VR, hr+0.2+VR, hr+HR+0.2, r+0.2+HR)+SAFE)
    else:
        l = B.GetLayerName(t.GetLayer()); a, b = t.GetStart(), t.GetEnd(); w = mm(t.GetWidth())/2
        mark_seg(blk[l], mm(a.x), mm(a.y), mm(b.x), mm(b.y), w+c+HW+SAFE)
        mark_seg(vblk, mm(a.x), mm(a.y), mm(b.x), mm(b.y), max(w+c+VR, w+0.2+HR)+SAFE)
for fp in B.GetFootprints():
    for pd in fp.Pads():
        n = pd.GetNetname()
        bb = pd.GetBoundingBox()
        if n == NET and n:
            if pd.GetDrillSize().x == 0:  # no via-in-pad
                mark_box(vblk, mm(bb.GetCenter().x), mm(bb.GetCenter().y), mm(bb.GetWidth())/2, mm(bb.GetHeight())/2, VR+0.05)
            continue
        c = max(clr(n), myc); cx, cy = mm(bb.GetCenter().x), mm(bb.GetCenter().y); hw, hh = mm(bb.GetWidth())/2, mm(bb.GetHeight())/2
        for l in ALL:
            if pd.IsOnLayer(lid(l)): mark_box(blk[l], cx, cy, hw, hh, c+HW+SAFE)
        if any(pd.IsOnLayer(lid(l)) for l in ALL): mark_box(vblk, cx, cy, hw, hh, max(c+VR, 0.2+HR)+SAFE)
        if pd.GetDrillSize().x > 0:
            p = pd.GetPosition(); hr = mm(pd.GetDrillSize().x)/2
            for l in ALL: mark_seg(blk[l], mm(p.x), mm(p.y), mm(p.x), mm(p.y), hr+0.2+HW+SAFE)
    for z in fp.Zones():  # footprint keepouts (U.FL)
        if z.GetIsRuleArea() and z.GetDoNotAllowTracks():
            bb = z.GetBoundingBox()
            for l in ALL:
                if z.IsOnLayer(lid(l)):
                    poly = z.Outline()
                    i0, i1, j0, j1 = win(mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom()), 0.3)
                    for j in range(j0, j1):
                        for i in range(i0, i1):
                            if poly.Collide(pcbnew.VECTOR2I(pcbnew.FromMM(float(xs[i])), pcbnew.FromMM(float(ys[j]))), pcbnew.FromMM(float(HW+0.02))): blk[l][j, i] = True
import os, json as _j
for job in (_j.load(open(os.environ["EXTRA"])) if os.environ.get("EXTRA") else []):
    if job["net"] == NET: continue
    for sg in job["segments"]:
        (ax, ay), (bx, by) = sg["start"], sg["end"]
        mark_seg(blk[sg["layer"]], ax, ay, bx, by, HW+0.1+HW+SAFE)
        mark_seg(vblk, ax, ay, bx, by, max(HW+0.1+VR, HW+0.2+HR)+SAFE)
    for (x, y) in job["vias"]:
        for l in ALL: mark_seg(blk[l], x, y, x, y, max(VR+0.1+HW, HR+0.2+HW)+SAFE)
        mark_seg(vblk, x, y, x, y, max(VR+0.1+VR, HR+0.2+VR)+SAFE)
for bx in filter(None, os.environ.get("NOVIA", "").split(";")):
    x0, y0, x1, y1 = map(float, bx.split(","))
    mark_box(vblk, (x0+x1)/2, (y0+y1)/2, (x1-x0)/2, (y1-y0)/2, 0.001)
# board edge
E = 0.25 + HW + SAFE
for l in ALL:
    a = blk[l]; k = int(math.ceil(E/R)); a[:k, :] = a[-k:, :] = True; a[:, :k] = a[:, -k:] = True
k = int(math.ceil((0.25+VR)/R)); vblk[:k, :] = vblk[-k:, :] = True; vblk[:, :k] = vblk[:, -k:] = True
for l in ["In1.Cu", "In3.Cu"]: blk[l][:] = True  # planes: no tracks
LI = {l: i for i, l in enumerate(LAY)}
def cell(x, y): return int(round((y-Y0)/R)), int(round((x-X0)/R))
sj, si = cell(sx, sy); gj, gi = cell(gx, gy)
VC = 1.2/R  # via cost in cells
start = [(0, (LI[l], sj, si)) for l in SL if l in LI]
goal = {(LI[l], gj, gi) for l in GL if l in LI}
for l in LAY:  # allow leaving the start/goal pad
    for (j, i) in [(sj, si), (gj, gi)]:
        blk[l][max(0,j-12):j+13, max(0,i-12):i+13] &= ~np.zeros((1,1),bool)
def h(n): return math.hypot(n[1]-gj, n[2]-gi)
dist = {}; prev = {}; pq = []
for c, n in start: dist[n] = 0; heapq.heappush(pq, (h(n), 0, n))
D8 = [(0,1,1),(1,0,1),(0,-1,1),(-1,0,1),(1,1,1.4142),(1,-1,1.4142),(-1,1,1.4142),(-1,-1,1.4142)]
found = None; it = 0
while pq:
    f, g, n = heapq.heappop(pq)
    if g > dist.get(n, 1e18): continue
    if n in goal: found = n; break
    it += 1
    if it > int(os.environ.get("MAXIT","4000000")): break
    li, j, i = n
    for dj, di, c in D8:
        jj, ii = j+dj, i+di
        if not (0 <= jj < NY and 0 <= ii < NX): continue
        m = (li, jj, ii)
        if blk[LAY[li]][jj, ii] and m not in goal and (abs(jj-sj) > 4 or abs(ii-si) > 4): continue
        ng = g + c + (0.3 if (dj, di) != prev.get(n, (None, None, (0,0)))[2] else 0)
        if ng < dist.get(m, 1e18): dist[m] = ng; prev[m] = (n, 'm', (dj, di)); heapq.heappush(pq, (ng+float(os.environ.get("W","1.3"))*h(m), ng, m))
    if not vblk[j, i]:
        for lj in range(len(LAY)):
            if lj == li: continue
            m = (lj, j, i)
            if blk[LAY[lj]][j, i]: continue
            ng = g + VC
            if ng < dist.get(m, 1e18): dist[m] = ng; prev[m] = (n, 'v', (0,0)); heapq.heappush(pq, (ng+float(os.environ.get("W","1.3"))*h(m), ng, m))
if not found: print("NO PATH", it); sys.exit(1)
path = [found]
while path[-1] in prev: path.append(prev[path[-1]][0])
path.reverse()
P = lambda n: (round(X0+n[2]*R, 3), round(Y0+n[1]*R, 3))
out = []; vias = []
seg_start = path[0]; last_dir = None
for a, b in zip(path, path[1:]):
    if a[0] != b[0]:
        if seg_start != a: out.append((LAY[a[0]], P(seg_start), P(a)))
        vias.append(P(a)); seg_start = b; last_dir = None; continue
    d = (b[1]-a[1], b[2]-a[2])
    if last_dir is not None and d != last_dir:
        out.append((LAY[a[0]], P(seg_start), P(a))); seg_start = a
    last_dir = d
if seg_start != path[-1]: out.append((LAY[path[-1][0]], P(seg_start), P(path[-1])))
import json
print(json.dumps({"net": NET, "segments": [{"layer": l, "start": s, "end": e} for l, s, e in out], "vias": vias}))
