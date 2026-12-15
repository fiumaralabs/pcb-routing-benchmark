"""Place all 78 footprints: hand-placed anchors + greedy numpy placer for passives.
Coordinates are relative to the board centre (OX, OY)."""
import sys, math
import numpy as np
import pcbnew
sys.path.insert(0, '/benchmark/runs/claudemax-script-2/scripts')
from common import *

SRC = WD + '/input/hardware/c1/c1.kicad_pcb'
DST = WD + '/out/c1.kicad_pcb'
b = pcbnew.LoadBoard(SRC)
FP = {f.GetReference(): f for f in b.GetFootprints()}

# ---------------------------------------------------------------- outline
W, H = 33.0, 31.0
for (x0, y0, x1, y1) in [(-W/2, -H/2, W/2, -H/2), (W/2, -H/2, W/2, H/2),
                         (W/2, H/2, -W/2, H/2), (-W/2, H/2, -W/2, -H/2)]:
    s = pcbnew.PCB_SHAPE(b)
    s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(P(x0, y0)); s.SetEnd(P(x1, y1))
    s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(MM(0.05))
    b.Add(s)

# ---------------------------------------------------------------- occupancy grid
RES = 0.05
GX0, GY0 = -W/2, -H/2
NX, NY = int(W/RES), int(H/RES)
occ = np.zeros((NY, NX), dtype=np.int32)

def mark(x0, y0, x1, y1, v=1):
    j0 = max(0, int(math.floor((x0 - GX0)/RES + 1e-6))); j1 = min(NX, int(math.ceil((x1 - GX0)/RES - 1e-6)))
    i0 = max(0, int(math.floor((y0 - GY0)/RES + 1e-6))); i1 = min(NY, int(math.ceil((y1 - GY0)/RES - 1e-6)))
    occ[i0:i1, j0:j1] = v

# board inset 0.3 mm
mark(-W/2, -H/2, W/2, -H/2 + 0.3); mark(-W/2, H/2 - 0.3, W/2, H/2)
mark(-W/2, -H/2, -W/2 + 0.3, H/2); mark(W/2 - 0.3, -H/2, W/2, H/2)

def place(ref, x, y, rot):
    f = FP[ref]
    if f.IsFlipped():
        f.Flip(f.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    f.SetOrientationDegrees(rot)
    f.SetPosition(P(x, y))

def crt_rel(ref, rot):
    """courtyard bbox relative to origin for a given rotation"""
    f = FP[ref]
    f.SetOrientationDegrees(rot); f.SetPosition(P(0, 0))
    cy = f.GetCourtyard(pcbnew.F_CrtYd)
    bb = cy.BBox() if cy.OutlineCount() else f.GetBoundingBox(False, False)
    return (pcbnew.ToMM(bb.GetLeft()) - OX, pcbnew.ToMM(bb.GetTop()) - OY,
            pcbnew.ToMM(bb.GetRight()) - OX, pcbnew.ToMM(bb.GetBottom()) - OY)

def pads_rel(ref, rot):
    f = FP[ref]
    f.SetOrientationDegrees(rot); f.SetPosition(P(0, 0))
    return {p.GetNumber(): rel(p.GetPosition()) for p in f.Pads() if p.GetNumber()}

def occupy(ref):
    f = FP[ref]
    cy = f.GetCourtyard(pcbnew.F_CrtYd)
    bb = cy.BBox() if cy.OutlineCount() else f.GetBoundingBox(False, False)
    (x0, y0), (x1, y1) = rel(bb.GetOrigin()), rel(bb.GetEnd())
    mark(x0, y0, x1, y1)

def pad(ref, num):
    for p in FP[ref].Pads():
        if p.GetNumber() == num:
            return rel(p.GetPosition())
    raise KeyError((ref, num))

# J20 castellation keep-out: pad bbox inflated by 0.5 mm
place('J20', 0, 0, 0)
for p in FP['J20'].Pads():
    if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
        bb = p.GetBoundingBox()
        (x0, y0), (x1, y1) = rel(bb.GetOrigin()), rel(bb.GetEnd())
        mark(x0 - 0.5, y0 - 0.5, x1 + 0.5, y1 + 0.5)
snap(b, 'place', 'outline + J20 castellations', placed=1, unrouted=None)

# ---------------------------------------------------------------- anchors
U3X, U3Y = -2.82, -3.625
U5X, U5Y = 11.2, -2.63
anchors = [
    # group: modem + LTE port in the free top-left corner, pin facing U3.35
    ('modem', [('U3', U3X, U3Y, 0), ('J1', -14.31, -11.6, 90)]),
    # host SoC + BLE port; pi-match chain straight up from ANT (pin 31); 32 MHz crystal on XC1/XC2
    ('host', [('U5', U5X, U5Y, 90), ('J2', 13.9, -13.3, 0), ('Y1', 9.25, -9.3, 270),
              ('C33', 9.0, -7.05, 90), ('C36', 10.2, -7.05, 90), ('C39', 6.7, -2.2, 270), ('FB2', 7.4, -6.75, 0), ('C31', 12.6, 1.79, 270), ('C32', 14.4, 1.79, 270),
              ('L4', 11.0, -7.06, 90), ('L5', 11.0, -8.55, 90), ('L6', 11.0, -10.04, 90),
              ('C40', 12.14, -7.805, 0), ('C41', 12.14, -9.295, 0), ('C42', 11.0, -11.53, 90)]),
    # flash in the free bottom-right corner, GNSS + its port bottom-centre
    ('flash+gnss', [('U8', 10.95, 11.8, 0), ('U10', 0.5, 11.4, 270), ('J10', 5.41, 11.7, 270)]),
    # 1V8 buck at bottom-left next to pad 13, bulk VIN caps in the bottom-left corner
    ('power', [('L1', -12.85, 8.25, 180), ('U1', -9.3, 8.0, 180),
               ('C2', -13.805, 3.735, 270), ('C3', -13.855, 13.15, 0), ('C9', -13.9, 11.2, 0)]),
    # modem VIN bank between pads 6/7 and U3 VIN pins (VIN pads inside the VIN strip), debug series R
    ('modem VIN bank', [('C5', -14.45, -2.63, 90), ('C4', -13.4, -2.63, 90), ('C7', -12.45, -2.63, 90),
                        ('C6', -12.45, 0.38, 270), ('C1', -14.405, 0.375, 270),
                        ('R74', -13.45, -5.77, 0), ('R75', -13.45, -4.6, 0)]),
]
placed = {'J20'}
for gname, items in anchors:
    for ref, x, y, r in items:
        place(ref, x, y, r)
        occupy(ref)
        placed.add(ref)
        snap(b, 'place', f'{gname}: {ref}', placed=len(placed), unrouted=None)

# reserved corridors (no parts): USB escape to pads 46-48, GNSS RF between U10 and J10
mark(-0.9, -14.0, 5.0, -12.3)
mark(6.32, U5Y, 7.53, U5Y + 3.67)          # U5 left-side escape (modem UART, I2C)
mark(7.53, U5Y + 3.67, 14.87, U5Y + 4.3)   # U5 bottom-side fanout strip
mark(11.4, U5Y - 4.47, 15.0, U5Y - 3.67)   # U5 top-right escape (SWD, CS, GPIO2, reset)
mark(11.4, -10.95, 13.5, -9.69)            # BLE feed L6 -> J2

# ---------------------------------------------------------------- greedy placer
def auto(ref, targets, rots=(0, 90, 180, 270), weight=None):
    """targets: {padnum: (x,y)}; minimise weighted pad-target distance over free positions"""
    best = None
    S = np.zeros((NY + 1, NX + 1), dtype=np.int64)
    S[1:, 1:] = occ.cumsum(0).cumsum(1)
    jj = np.arange(NX)[None, :]; ii = np.arange(NY)[:, None]
    for rot in rots:
        cx0, cy0, cx1, cy1 = crt_rel(ref, rot)
        pr = pads_rel(ref, rot)
        # origin at grid point (GX0 + j*RES, GY0 + i*RES)
        dj0 = int(math.floor(cx0/RES + 1e-6)); dj1 = int(math.ceil(cx1/RES - 1e-6))
        di0 = int(math.floor(cy0/RES + 1e-6)); di1 = int(math.ceil(cy1/RES - 1e-6))
        J0 = np.arange(NX) + dj0; J1 = np.arange(NX) + dj1
        I0 = np.arange(NY) + di0; I1 = np.arange(NY) + di1
        okj = (J0 >= 0) & (J1 <= NX); oki = (I0 >= 0) & (I1 <= NY)
        J0c = np.clip(J0, 0, NX); J1c = np.clip(J1, 0, NX); I0c = np.clip(I0, 0, NY); I1c = np.clip(I1, 0, NY)
        tot = S[I1c][:, J1c] - S[I0c][:, J1c] - S[I1c][:, J0c] + S[I0c][:, J0c]
        free = (tot == 0) & okj[None, :] & oki[:, None]
        if not free.any():
            continue
        X = GX0 + jj*RES; Y = GY0 + ii*RES
        cost = np.zeros((NY, NX))
        for pn, (tx, ty) in targets.items():
            px, py = pr[pn]
            w = (weight or {}).get(pn, 1.0)
            cost = cost + w*np.hypot(X + px - tx, Y + py - ty)
        cost = np.where(free, cost, np.inf)
        k = np.unravel_index(np.argmin(cost), cost.shape)
        c = cost[k]
        if best is None or c < best[0]:
            best = (c, GX0 + k[1]*RES, GY0 + k[0]*RES, rot)
    if best is None:
        raise RuntimeError('no room for ' + ref)
    c, x, y, rot = best
    place(ref, round(float(x), 3), round(float(y), 3), int(rot))
    occupy(ref)
    placed.add(ref)
    return best

def mid(*pts):
    return (sum(p[0] for p in pts)/len(pts), sum(p[1] for p in pts)/len(pts))

U5p = lambda n: pad('U5', str(n))
U3p = lambda n: pad('U3', str(n))
Jp = lambda n: pad('J20', str(n))
DEC = 4.0   # weight pulling a decoupling cap onto its pin
groups = [
    ('crystals', [
        ('Y2', lambda: {'1': U5p(1), '2': U5p(2)}, None),
    ]),
    ('U5 decoupling', [
        ('C34', lambda: {'1': mid(U5p(47), U5p(48))}, {'1': DEC}),
        ('C35', lambda: {'1': U5p(45)}, {'1': DEC}),
        ('L3', lambda: {'1': U5p(46), '2': U5p(45)}, None),
        ('C37', lambda: {'1': U5p(33)}, {'1': DEC}),
        ('C30', lambda: {'1': mid(U5p(10), U5p(22))}, {'1': DEC}),
    ]),
    ('reset RC', [
        ('C44', lambda: {'1': U5p(30)}, {'1': DEC}),
        ('R33', lambda: {'2': U5p(30), '1': Jp(42)}, None),
        ('C45', lambda: {'1': Jp(42)}, None),
        ('R34', lambda: {'2': Jp(42)}, None),
    ]),
    ('modem UART series', [
        ('R68', lambda: {'1': U5p(37), '2': U3p(17)}, None),
        ('R69', lambda: {'1': U5p(38), '2': U3p(18)}, None),
        ('R71', lambda: {'1': U5p(42), '2': U3p(22)}, None),
        ('R70', lambda: {'1': U5p(41), '2': U3p(23)}, None),
        ('R73', lambda: {'1': U5p(12), '2': U3p(16)}, None),
        ('R72', lambda: {'1': U5p(11), '2': U3p(25)}, None),
    ]),
    ('flash support', [
        ('C43', lambda: {'1': pad('U8', '8')}, {'1': DEC}),
        ('R30', lambda: {'2': pad('U8', '1')}, None),
        ('R31', lambda: {'2': pad('U8', '3')}, None),
        ('R32', lambda: {'2': pad('U8', '7')}, None),
    ]),
    ('modem control', [
        ('Q1', lambda: {'2': U5p(15), '5': U5p(16), '6': U3p(7), '3': U3p(15)}, None),
    ]),
    ('modem control pulldowns', [
        ('R66', lambda: {'1': pad('Q1', '2')}, None),
        ('R67', lambda: {'1': pad('Q1', '5')}, None),
        ('C22', lambda: {'1': U3p(24)}, {'1': DEC}),
    ]),
    ('SIM2', [
        ('R24', lambda: {'1': U3p(62), '2': Jp(51)}, {'1': 1.2}),
        ('R25', lambda: {'1': U3p(63), '2': Jp(52)}, {'1': 1.2}),
        ('R26', lambda: {'1': U3p(64), '2': Jp(53)}, {'1': 1.2}),
        ('C27', lambda: {'1': Jp(51)}, None),
        ('C28', lambda: {'1': Jp(52)}, None),
        ('C29', lambda: {'1': Jp(53)}, None),
    ]),
    ('SIM1', [
        ('C26', lambda: {'1': U3p(14)}, {'1': DEC}),
        ('R21', lambda: {'1': U3p(13), '2': Jp(19)}, {'1': 1.2}),
        ('R22', lambda: {'1': U3p(12), '2': Jp(18)}, {'1': 1.2}),
        ('R23', lambda: {'1': U3p(11), '2': Jp(17)}, {'1': 1.2}),
        ('C23', lambda: {'1': Jp(19)}, None),
        ('C24', lambda: {'1': Jp(18)}, None),
        ('C25', lambda: {'1': Jp(17)}, None),
        ('R27', lambda: {'2': Jp(16)}, None),
    ]),
    ('I2C pull-ups', [
        ('R90', lambda: {'2': Jp(31)}, None),
        ('R91', lambda: {'2': Jp(30)}, None),
    ]),
    ('GNSS support', [
        ('C81', lambda: {'1': pad('U10', 'B1')}, {'1': DEC}),
        ('C80', lambda: {'1': pad('U10', 'J4')}, {'1': DEC}),
        ('R80', lambda: {'1': pad('U10', 'G7')}, None),
        ('R81', lambda: {'1': pad('U10', 'F9')}, None),
    ]),
    ('buck caps', [
        ('C8', lambda: {'1': mid(pad('U1', '2'), pad('U1', '4'))}, {'1': DEC}),
    ]),
]
for gname, items in groups:
    for ref, tg, w in items:
        c, x, y, r = auto(ref, tg(), weight=w)
        print(f'{gname:22s} {ref:4s} -> ({x:7.2f},{y:7.2f}) r{r:3d} cost {c:.2f}')
        snap(b, 'place', f'{gname}: {ref}', placed=len(placed), unrouted=None)

missing = set(FP) - placed
assert not missing, missing
pcbnew.SaveBoard(DST, b)
print('placed', len(placed))
