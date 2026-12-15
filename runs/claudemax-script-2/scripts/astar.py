"""Tiny grid A* for the odd connection the autorouter leaves open.
usage: astar.py board.kicad_pcb NET REF.PAD REF.PAD out.kicad_pcb"""
import sys, math, heapq
import numpy as np
sys.path.insert(0, '/benchmark/runs/claudemax-script-2/scripts')
from common import *

src, netname, pa, pb, dst = sys.argv[1:6]
b = pcbnew.LoadBoard(src)
NETC = b.FindNet(netname).GetNetCode()
RES = 0.05
X0, Y0 = -16.5, -15.5
NX, NY = int(33/RES) + 1, int(31/RES) + 1
LAYERS = [pcbnew.F_Cu, pcbnew.In2_Cu, pcbnew.In4_Cu, pcbnew.B_Cu]
W = 0.127                     # track width
CL = float(__import__("os").environ.get("ACL", "0.135"))
VIA_R = 0.15
gx = X0 + np.arange(NX)*RES
gy = Y0 + np.arange(NY)*RES
block = np.zeros((len(LAYERS), NY, NX), bool)    # track centre forbidden
vblock = np.zeros((NY, NX), bool)                 # via centre forbidden (all layers)

def window(x0, y0, x1, y1, m):
    j0 = max(0, int((min(x0, x1) - m - X0)/RES)); j1 = min(NX, int((max(x0, x1) + m - X0)/RES) + 2)
    i0 = max(0, int((min(y0, y1) - m - Y0)/RES)); i1 = min(NY, int((max(y0, y1) + m - Y0)/RES) + 2)
    return i0, i1, j0, j1

def seg_mask(x0, y0, x1, y1, r, i0, i1, j0, j1):
    X, Y = np.meshgrid(gx[j0:j1], gy[i0:i1])
    dx, dy = x1 - x0, y1 - y0
    L2 = dx*dx + dy*dy
    u = np.zeros_like(X) if L2 == 0 else np.clip(((X - x0)*dx + (Y - y0)*dy)/L2, 0, 1)
    return np.hypot(X - x0 - u*dx, Y - y0 - u*dy) < r

def add_seg(li_list, x0, y0, x1, y1, hw, via_too=True, is_via=False):
    m_t = hw + CL + W/2
    m_v = 0.435 if is_via else hw + CL + VIA_R + 0.03
    i0, i1, j0, j1 = window(x0, y0, x1, y1, max(m_t, m_v))
    if i0 >= i1 or j0 >= j1:
        return
    mt = seg_mask(x0, y0, x1, y1, m_t, i0, i1, j0, j1)
    for li in li_list:
        block[li, i0:i1, j0:j1] |= mt
    if via_too:
        vblock[i0:i1, j0:j1] |= seg_mask(x0, y0, x1, y1, m_v, i0, i1, j0, j1)

def add_rect(li_list, x0, y0, x1, y1, via_too=True):
    for li in li_list:
        i0, i1, j0, j1 = window(x0, y0, x1, y1, CL + W/2)
        block[li, i0:i1, j0:j1] = True
    if via_too:
        i0, i1, j0, j1 = window(x0, y0, x1, y1, CL + VIA_R + 0.03)
        vblock[i0:i1, j0:j1] = True

LI = {L: i for i, L in enumerate(LAYERS)}
for t in b.GetTracks():
    if t.GetNetCode() == NETC:
        continue
    if t.Type() == pcbnew.PCB_VIA_T:
        x, y = rel(t.GetPosition())
        r = pcbnew.ToMM(t.GetWidth())/2
        add_seg(list(range(4)), x, y, x, y, r + 0.026, is_via=True)  # hole rule: 0.2 from 0.15 drill
    else:
        (x0, y0), (x1, y1) = rel(t.GetStart()), rel(t.GetEnd())
        if t.GetLayer() in LI:
            add_seg([LI[t.GetLayer()]], x0, y0, x1, y1, pcbnew.ToMM(t.GetWidth())/2)
for f in b.GetFootprints():
    for p in f.Pads():
        if p.GetNetCode() == NETC and p.GetNetCode() > 0:
            continue
        bb = p.GetBoundingBox()
        (x0, y0), (x1, y1) = rel(bb.GetOrigin()), rel(bb.GetEnd())
        lis = [LI[L] for L in LAYERS if p.IsOnLayer(L)]
        if p.GetDrillSize().x > 0:
            lis = list(range(4))
            x0 -= 0.07; y0 -= 0.07; x1 += 0.07; y1 += 0.07   # hole clearance margin
        add_rect(lis, x0, y0, x1, y1, via_too=bool(lis))
    for z in f.Zones():          # footprint keepouts
        bb = z.GetBoundingBox()
        (x0, y0), (x1, y1) = rel(bb.GetOrigin()), rel(bb.GetEnd())
        add_rect([0], x0, y0, x1, y1)
for z in b.Zones():
    if z.GetNetCode() == NETC or z.GetLayer() not in LI:
        continue
    if z.GetLayer() in (pcbnew.F_Cu, pcbnew.B_Cu) and z.GetNetname() == 'VIN':
        bb = z.GetBoundingBox()
        (x0, y0), (x1, y1) = rel(bb.GetOrigin()), rel(bb.GetEnd())
        add_rect([LI[z.GetLayer()]], x0, y0, x1, y1, via_too=False)
# board edge 0.25 + margin
for li in range(4):
    e = int((0.25 + W/2 + 0.05)/RES)
    block[li, :e, :] = block[li, -e:, :] = True; block[li, :, :e] = block[li, :, -e:] = True
e = int((0.25 + VIA_R + 0.05)/RES)
vblock[:e, :] = vblock[-e:, :] = True; vblock[:, :e] = vblock[:, -e:] = True

def padinfo(s):
    ref, num = s.split('.')
    p = next(p for p in b.FindFootprintByReference(ref).Pads() if p.GetNumber() == num)
    return p, rel(p.GetPosition())
(p1, s_xy), (p2, g_xy) = padinfo(pa), padinfo(pb)
cell = lambda x, y: (int(round((y - Y0)/RES)), int(round((x - X0)/RES)))
si, sj = cell(*s_xy); gi, gj = cell(*g_xy)
# start/goal pads are on F.Cu; allow the pad footprint area itself
for (p, (x, y)) in [(p1, s_xy), (p2, g_xy)]:
    bb = p.GetBoundingBox()
    (x0, y0), (x1, y1) = rel(bb.GetOrigin()), rel(bb.GetEnd())
    i0, i1, j0, j1 = window(x0, y0, x1, y1, -0.02)
    block[0, i0:i1, j0:j1] = False

VIA_COST = 40
moves = [(0, 1, 1.0), (1, 0, 1.0), (0, -1, 1.0), (-1, 0, 1.0), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)]
goal = (0, gi, gj)
h = lambda i, j: math.hypot(i - gi, j - gj)
import os
if os.environ.get('START_XY'):          # start from an existing via of this net (all layers)
    sx, sy = map(float, os.environ['START_XY'].split(','))
    si, sj = cell(sx, sy)
    for li in range(4):
        block[li, si-2:si+3, sj-2:sj+3] = False
    openq = [(h(si, sj), 0.0, (li, si, sj), None) for li in range(4)]
else:
    openq = [(h(si, sj), 0.0, (0, si, sj), None)]
came = {}
gbest = {q[2]: 0.0 for q in openq}
found = None
while openq:
    f, g, st, par = heapq.heappop(openq)
    if st in came:
        continue
    came[st] = par
    if st == goal:
        found = st; break
    l, i, j = st
    for di, dj, c in moves:
        ni, nj = i + di, j + dj
        if 0 <= ni < NY and 0 <= nj < NX and not block[l, ni, nj]:
            ns = (l, ni, nj); ng = g + c + (0.3 if l == 0 else 0)
            if ng < gbest.get(ns, 1e18):
                gbest[ns] = ng; heapq.heappush(openq, (ng + h(ni, nj), ng, ns, st))
    if not vblock[i, j]:
        for nl in range(4):
            if nl != l and not block[nl, i, j]:
                ns = (nl, i, j); ng = g + VIA_COST
                if ng < gbest.get(ns, 1e18):
                    gbest[ns] = ng; heapq.heappush(openq, (ng + h(i, j), ng, ns, st))
if not found:
    import collections
    print('expanded', len(came), 'layers reached', collections.Counter(k[0] for k in came))
    xs=[X0+k[2]*RES for k in came]; ys=[Y0+k[1]*RES for k in came]
    print('x range', min(xs), max(xs), 'y range', min(ys), max(ys))
    for yy in [-3.75,-3.7,-3.65,-3.6,-3.55,-3.5]:
        i=int(round((yy-Y0)/RES))
        print(yy, ''.join('#' if block[0,i,int(round((xx-X0)/RES))] else ('v' if not vblock[i,int(round((xx-X0)/RES))] else '.') for xx in [14.0+0.05*k for k in range(30)]))
    sys.exit(1)
path = []
st = found
while st:
    path.append(st); st = came[st]
path.reverse()
# emit: compress straight runs, vias at layer changes
net = b.FindNet(netname)
pts = [(path[0][0], X0 + path[0][2]*RES, Y0 + path[0][1]*RES)]
for k in range(1, len(path)):
    l, i, j = path[k]
    pts.append((l, X0 + j*RES, Y0 + i*RES))
def emit_track(l, a, c):
    t = pcbnew.PCB_TRACK(b); t.SetStart(P(*a)); t.SetEnd(P(*c)); t.SetWidth(MM(W))
    t.SetLayer(LAYERS[l]); t.SetNet(net); b.Add(t)
run = [pts[0]]
nseg = nvia = 0
def flush(run):
    global nseg
    if len(run) < 2:
        return
    # merge collinear
    out = [run[0]]
    for k in range(1, len(run) - 1):
        (l0, x0, y0), (l1, x1, y1), (l2, x2, y2) = out[-1], run[k], run[k + 1]
        if abs((x1 - x0)*(y2 - y1) - (y1 - y0)*(x2 - x1)) > 1e-9:
            out.append(run[k])
    out.append(run[-1])
    for a, c in zip(out, out[1:]):
        emit_track(a[0], a[1:], c[1:]); nseg += 1
for k in range(1, len(pts)):
    if pts[k][0] != run[-1][0]:
        flush(run)
        v = pcbnew.PCB_VIA(b); v.SetPosition(P(*pts[k][1:])); v.SetWidth(MM(0.3)); v.SetDrill(MM(0.15))
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); v.SetNet(net); b.Add(v); nvia += 1
        run = [pts[k]]
    else:
        run.append(pts[k])
flush(run)
pcbnew.SaveBoard(dst, b)
print('path cells', len(path), 'segments', nseg, 'vias', nvia, 'layers', sorted({LAYERS[p[0]] for p in path}))
