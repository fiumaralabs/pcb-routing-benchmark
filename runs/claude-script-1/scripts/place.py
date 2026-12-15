import sys, math, pcbnew
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *

b = pcbnew.LoadBoard(W + '/hardware/c1/c1.kicad_pcb')   # pristine parked input
fps = {f.GetReference(): f for f in b.GetFootprints()}

# --- outline: 33 x 31 mm, centred on J20 -----------------------------------
for x0, y0, x1, y1 in [(-16.5, -15.5, 16.5, -15.5), (16.5, -15.5, 16.5, 15.5),
                       (16.5, 15.5, -16.5, 15.5), (-16.5, 15.5, -16.5, -15.5)]:
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(P(x0, y0)); s.SetEnd(P(x1, y1)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1))
    b.Add(s)
fps['J20'].SetPosition(P(0, 0))
frame(b, 'place', 'outline+J20')

def pad(spec):
    r, n = spec.split('.')
    return rel([p for p in fps[r].Pads() if p.GetNumber() == n][0].GetPosition())

def cy_rect(fp):
    bb = fp.GetCourtyard(pcbnew.F_CrtYd).BBox()
    x0, y0 = rel(bb.GetOrigin()); x1, y1 = rel(bb.GetEnd())
    return (x0, y0, x1, y1)

def put(ref, x, y, rot=0, toward=None):
    """Place; with toward=pad spec, pick rot or rot+180 so pad 1 faces it."""
    f = fps[ref]
    best = None
    for r in ([rot, rot + 180] if toward else [rot]):
        f.SetOrientationDegrees(r % 360); f.SetPosition(P(x, y))
        p1 = [p for p in f.Pads() if p.GetNumber() == '1']
        if not toward or not p1: best = r; break
        tx, ty = pad(toward); px, py = rel(p1[0].GetPosition())
        d = math.hypot(tx - px, ty - py)
        if best is None or d < best[1]: best = (r, d)
    r = best if not isinstance(best, tuple) else best[0]
    f.SetOrientationDegrees(r % 360); f.SetPosition(P(x, y))

placed = {}
def lock(ref): placed[ref] = cy_rect(fps[ref])

# forbidden: castellation keep-in (pad bbox + 0.5 mm), board margin
forbid = []
for p in fps['J20'].Pads():
    if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
        bb = p.GetBoundingBox(); x0, y0 = rel(bb.GetOrigin()); x1, y1 = rel(bb.GetEnd())
        forbid.append((x0 - 0.5, y0 - 0.5, x1 + 0.5, y1 + 0.5))
LIM = (-16.2, -15.2, 16.2, 15.2)

def why(r, gap=0.06, skip=None):
    return [k for k, q in placed.items() if k != skip and r[0] < q[2] + gap and q[0] < r[2] + gap and r[1] < q[3] + gap and q[1] < r[3] + gap], [q for q in forbid if r[0] < q[2] and q[0] < r[2] and r[1] < q[3] and q[1] < r[3]]

def ok(r, gap=0.06, skip=None):
    if r[0] < LIM[0] or r[1] < LIM[1] or r[2] > LIM[2] or r[3] > LIM[3]: return False
    for k, q in placed.items():
        if k != skip and r[0] < q[2] + gap and q[0] < r[2] + gap and r[1] < q[3] + gap and q[1] < r[3] + gap:
            return False
    for q in forbid:
        if r[0] < q[2] and q[0] < r[2] and r[1] < q[3] and q[1] < r[3]: return False
    return True

def legal(ref, x, y, rots=(0, 90), toward=None, maxr=8.0):
    f = fps[ref]
    shapes = []
    for r in rots:
        put(ref, 0, 0, r, toward); c = cy_rect(f)
        shapes.append((f.GetOrientationDegrees(), c))
    best = None
    step = 0.1
    for k in range(int(maxr / step) + 1):
        rad = k * step
        n = max(1, int(2 * math.pi * rad / step))
        for i in range(n):
            a = 2 * math.pi * i / n
            cx, cyy = x + rad * math.cos(a), y + rad * math.sin(a)
            for r, c in shapes:
                rr = (c[0] + cx, c[1] + cyy, c[2] + cx, c[3] + cyy)
                if ok(rr):
                    best = (cx, cyy, r); break
            if best: break
        if best: break
    if not best:
        print('NO SPOT', ref); return
    put(ref, round(best[0], 2), round(best[1], 2), best[2], toward)
    lock(ref)

def mid(*specs):
    pts = [pad(s) for s in specs]
    return sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)

# ---- 1. anchors: modem, host, flash ------------------------------------------
put('U3', -4.65, 5.30, 0); lock('U3')
put('U5', 10.5, -2.5, 90); lock('U5')
put('U8', 11.3, 5.6, 0); lock('U8')
for r in ('U3', 'U5', 'U8'):
    assert ok(placed[r], skip=r), (r, why(placed[r], skip=r))
frame(b, 'place', 'ICs U3/U5/U8')

# ---- 2. RF connectors ------------------------------------------------------------
put('J1', -11.25, -5.85, 0); lock('J1')
put('J2', 13.9, -12.3, 270); lock('J2')
put('U10', -2.5, -7.0, 0); lock('U10')
put('J10', 1.6, -11.95, 0); lock('J10')
for r in ('J1', 'J2', 'U10', 'J10'):
    assert ok(placed[r], skip=r), (r, why(placed[r], skip=r))
frame(b, 'place', 'RF connectors + GNSS')
print('J1.1', pad('J1.1'), 'U3.35', pad('U3.35'))
print('J2.1', pad('J2.1'), 'U5.31', pad('U5.31'))
print('J10.1', pad('J10.1'), 'U10.B9', pad('U10.B9'))

# ---- 3. power: bulk, buck, VIN strip beside modem VIN pins ------------------------
for ref, x, y, r, tw in [('C2', -13.85, -13.95, 0, None), ('C3', -13.85, -11.5, 0, None),
                         ('C8', -13.4, -8.6, 0, 'U1.2'), ('U1', -10.32, -8.85, 0, None),
                         ('L1', -6.85, -11.8, 0, 'U1.5'), ('C9', -6.6, -8.3, 0, 'L1.2')]:
    put(ref, x, y, r, tw); lock(ref); assert ok(placed[ref], skip=ref), (ref, why(placed[ref], skip=ref))
frame(b, 'place', 'buck + bulk')
for ref, y, tw in [('R74', -2.55, 'U3.38'), ('R75', -0.95, 'U3.39'), 
                   ('C4', 3.05, 'U3.42'), ('C6', 6.95, 'U3.42'), ('C7', 9.15, 'U3.43'),
                   ('C5', 11.25, 'U3.43')]:
    put(ref, -14.4, y, 90, tw if ref[0] == 'C' else None); lock(ref); assert ok(placed[ref], skip=ref), (ref, why(placed[ref], skip=ref))
for ref in ('R74', 'R75'):   # pad 2 (modem side) toward modem
    f = fps[ref]; p2 = [p for p in f.Pads() if p.GetNumber() == '2'][0]
    if rel(p2.GetPosition())[1] < rel(f.GetPosition())[1] and ref == 'R74': pass
frame(b, 'place', 'modem VIN decoupling strip')

# ---- 4. host support: crystals, DEC network, RF match -----------------------------
put('Y1', 7.6, -7.6, 0); lock('Y1')
put('Y2', 5.9, 3.4, 90); lock('Y2'); assert ok(placed['Y2'], skip='Y2'), why(placed['Y2'], skip='Y2')
for ref, x, y, r, tw in [('L4', 10.3, -7.0, 90, 'U5.31'), ('L5', 10.3, -8.55, 90, 'L4.2'),
                         ('L6', 10.3, -10.1, 90, 'L5.2'), ('C40', 11.56, -7.8, 0, 'L4.2'),
                         ('C41', 11.56, -9.35, 0, 'L5.2')]:
    put(ref, x, y, r, tw); lock(ref); assert ok(placed[ref], skip=ref), (ref, why(placed[ref], skip=ref))
put('C42', 10.95, -13.0, 90, 'L6.2'); lock('C42'); assert ok(placed['C42'], skip='C42'), why(placed['C42'], skip='C42')
frame(b, 'place', 'crystals + BLE match')

# keep passives off the hand-routed RF50 paths
placed['rf_lte'] = (-11.65, -4.0, -10.85, -1.5)
placed['rf_gnss'] = (-0.75, -10.6, 2.0, -8.2)
placed['rf_ble'] = (9.8, -13.8, 12.8, -5.9)

def L(ref, tgt, tw=None, rots=(0, 90)):
    x, y = mid(*tgt) if isinstance(tgt, tuple) else pad(tgt)
    legal(ref, x, y, rots, tw)

# ---- 5. host decoupling, closest first ----------------------------------------
for ref, tgt in [('C31', 'U5.48'), ('C32', 'U5.36'), ('C33', 'U5.10'), ('C34', 'U5.22'),
                 ('C35', 'U5.45'), ('C36', 'U5.43'), ('C37', 'U5.33'), ('C43', 'U8.8')]:
    L(ref, tgt, tgt)
L('L3', 'U5.46', 'U5.46'); L('FB2', ('U5.45', 'U5.43'), 'U5.45'); L('C39', 'U5.43', 'U5.43')
L('C30', ('U5.47', 'U5.48'), 'U5.47')
frame(b, 'place', 'host decoupling')
L('C22', 'U3.24', 'U3.24'); L('C1', 'J20.6', 'J20.6')
frame(b, 'place', 'modem IO + VIN cap')

# ---- 6. modem <-> host series resistors, Q1 ---------------------------------------
for ref, tgt in [('R68', ('U5.37', 'U3.17')), ('R69', ('U5.38', 'U3.18')), ('R70', ('U5.41', 'U3.23')),
                 ('R71', ('U5.42', 'U3.22')), ('R72', ('U5.11', 'U3.25')), ('R73', ('U5.12', 'U3.16'))]:
    L(ref, tgt, tgt[0])
L('Q1', ('U3.15', 'U3.14')); L('R66', 'Q1.2'); L('R67', 'Q1.5')
frame(b, 'place', 'modem interface')

# ---- 7. reset, I2C, flash straps, SIM -------------------------------------------
L('C44', 'U5.30', 'U5.30'); L('R33', ('U5.30', 'J20.42'), 'J20.42')
L('C45', 'J20.42', 'J20.42'); L('R34', 'J20.42', 'J20.42')
L('R90', 'J20.31', 'J20.31'); L('R91', 'J20.30', 'J20.30'); L('R27', 'U5.28', 'U5.28')
L('R30', 'U8.1', 'U8.1'); L('R31', 'U8.3', 'U8.3'); L('R32', 'U8.7', 'U8.7')
frame(b, 'place', 'reset/I2C/flash straps')
for r, c, u, j in [('R21', 'C23', 'U3.13', 'J20.19'), ('R22', 'C24', 'U3.12', 'J20.18'), ('R23', 'C25', 'U3.11', 'J20.17')]:
    L(r, u, u); L(c, r + '.2', r + '.2')
L('C26', 'U3.14', 'U3.14')
frame(b, 'place', 'SIM1')
for r, c, u, j in [('R24', 'C27', 'U3.62', 'J20.51'), ('R25', 'C28', 'U3.63', 'J20.52'), ('R26', 'C29', 'U3.64', 'J20.53')]:
    L(r, (u, j, j), u); L(c, j, j)
frame(b, 'place', 'SIM2')
L('R80', 'U10.G7'); L('R81', 'U10.F9'); L('C80', 'U10.B1', 'U10.B1'); L('C81', 'U10.J4', 'U10.J4')
frame(b, 'place', 'GNSS straps')
for f in b.GetFootprints():
    x, y = rel(f.GetPosition())
    if abs(x) > 20: print('UNPLACED', f.GetReference())
pcbnew.SaveBoard(PCB, b)
