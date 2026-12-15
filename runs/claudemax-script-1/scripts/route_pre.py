# Pre-route: GND planes, RF50 GCPW feeds, VIN feed zone, GND via fanout.
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from common import *

src, dst = sys.argv[1], sys.argv[2]
FR = "frames" in sys.argv
b = load(src)
F, B = pcbnew.F_Cu, pcbnew.B_Cu
TOMM = pcbnew.ToMM

def pad(ref, num):
    return [p for p in b.FindFootprintByReference(ref).Pads() if p.GetNumber() == num]

def xy(item):
    v = item.GetPosition()
    return (TOMM(v.x) - OX, TOMM(v.y) - OY)

def track(netname, pts, w, layer=F, lock=True):
    n = b.FindNet(netname)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(b)
        t.SetStart(P(x0, y0)); t.SetEnd(P(x1, y1)); t.SetWidth(mm(w))
        t.SetLayer(layer); t.SetNet(n); t.SetLocked(lock)
        b.Add(t)

def via(netname, x, y, d=0.4, dr=0.2, lock=True):
    v = pcbnew.PCB_VIA(b)
    v.SetViaType(pcbnew.VIATYPE_THROUGH)
    v.SetPosition(P(x, y)); v.SetWidth(mm(d)); v.SetDrill(mm(dr))
    v.SetNet(b.FindNet(netname)); v.SetLocked(lock)
    b.Add(v)
    return v

def zone(netname, layer, poly, prio=0, clr=0.2, minw=0.2, conn=pcbnew.ZONE_CONNECTION_THERMAL, name=""):
    z = pcbnew.ZONE(b)
    z.SetLayer(layer); z.SetNet(b.FindNet(netname))
    ol = z.Outline(); ol.NewOutline()
    for x, y in poly:
        ol.Append(mm(OX + x), mm(OY + y))
    z.SetAssignedPriority(prio); z.SetLocalClearance(mm(clr)); z.SetMinThickness(mm(minw))
    z.SetPadConnection(conn); z.SetThermalReliefGap(mm(0.2)); z.SetThermalReliefSpokeWidth(mm(0.25))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    if name: z.SetZoneName(name)
    b.Add(z)
    return z

def fill():
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())

E = 0.3   # plane inset from the board edge
BOARD = [(-BW/2 + E, -BH/2 + E), (BW/2 - E, -BH/2 + E), (BW/2 - E, BH/2 - E), (-BW/2 + E, BH/2 - E)]

# ---- 1. solid GND reference planes ----
zone("GND", pcbnew.In1_Cu, BOARD, clr=0.2, conn=pcbnew.ZONE_CONNECTION_FULL, name="GND_In1")
zone("GND", pcbnew.In4_Cu, BOARD, clr=0.2, conn=pcbnew.ZONE_CONNECTION_FULL, name="GND_In4")
if FR: fill(); frame(b, "route", "GND reference planes In1/In4")

# ---- 2. RF50 feeds (0.199 mm, F.Cu, no vias) ----
W = 0.199
j1 = xy(pad("J1", "1")[0]); u3 = xy(pad("U3", "35")[0])
bend = u3[1] - 0.35 - abs(u3[0] - j1[0])          # 45 deg leg ends 0.35 above the pad centre
track("/Modem and SIM/LTE_ANT", [j1, (j1[0], bend), (u3[0], u3[1] - 0.35), u3], W)
if FR: frame(b, "route", "LTE feed J1-U3")
r = xy(pad("U5", "31")[0])
l4a, l4b = xy(pad("L4", "1")[0]), xy(pad("L4", "2")[0])
l5a, l5b = xy(pad("L5", "1")[0]), xy(pad("L5", "2")[0])
l6a, l6b = xy(pad("L6", "1")[0]), xy(pad("L6", "2")[0])
c40, c41, c42 = xy(pad("C40", "1")[0]), xy(pad("C41", "1")[0]), xy(pad("C42", "1")[0])
j2 = xy(pad("J2", "1")[0])
track("/Host and flash/HOST_RF", [r, l4a], W)
track("/Host and flash/RF_MATCH1", [l4b, l5a], W); track("/Host and flash/RF_MATCH1", [(l4b[0], c40[1]), c40], W)
track("/Host and flash/RF_MATCH2", [l5b, l6a], W); track("/Host and flash/RF_MATCH2", [(l5b[0], c41[1]), c41], W)
k = (l6b[0], c42[1])
track("/Host and flash/BLE_UFL", [l6b, k, c42], W)
yk = j2[1] + 0.625                                  # below the U.FL keepout notch
track("/Host and flash/BLE_UFL", [k, (k[0] + (k[1] - yk), yk), (j2[0], yk), j2], W)
if FR: frame(b, "route", "BLE match chain U5-L4-L5-L6-J2")
g1 = xy(pad("J10", "1")[0]); g2 = xy(pad("U10", "B9")[0])
xv = g2[0] - 0.5
track("/GNSS/GNSS_ANT", [g1, (g1[0] + 0.375, g1[1]), (xv, g1[1] + (xv - g1[0] - 0.375)), (xv, g2[1]), g2], W)
if FR: frame(b, "route", "GNSS feed J10-U10")

# ---- 3. VIN feed: F.Cu zone from edge pads 6/7 to the modem VIN pins + bank ----
VINPOLY = [(-16.5, -2.45), (-14.75, -2.45), (-14.75, -3.3), (-12.85, -3.3), (-12.85, -1.3), (-11.5, -1.3),
           (-11.5, 4.9), (-13.6, 4.9), (-13.6, -0.95), (-16.5, -0.95)]
zone("VIN", F, VINPOLY, prio=5, clr=0.15, minw=0.2, conn=pcbnew.ZONE_CONNECTION_FULL, name="VIN_feed")
p7 = xy(pad("J20", "7")[0])
track("VIN", [(p7[0] + 0.6, p7[1]), (p7[0] + 0.6, -1.3)], 0.5)
if FR: fill(); frame(b, "route", "VIN feed zone + modem bank")

# ---- 4. exposed pads: thermal vias + GND pin tie-ins ----
def epvias(ref, num, offs):
    c = xy(pad(ref, num)[0]); fp = b.FindFootprintByReference(ref)
    a = math.radians(fp.GetOrientationDegrees())
    for ox, oy in offs:
        rx, ry = ox * math.cos(a) + oy * math.sin(a), -ox * math.sin(a) + oy * math.cos(a)
        via("GND", c[0] + rx, c[1] + ry, 0.4, 0.2)
epvias("U5", "49", [(0, 0), (1.1, 1.1), (-1.1, 1.1), (1.1, -1.1), (-1.1, -1.1)])
epvias("U8", "9", [(0, -1.0), (0, 1.0), (-0.85, 0), (0.85, 0)])
for ref, num, ep in (("U5", "32", "49"), ("U5", "44", "49"), ("U8", "4", "9")):
    a = xy(pad(ref, num)[0]); c = xy(pad(ref, ep)[0])
    d = (c[0] - a[0], c[1] - a[1]); L = math.hypot(*d)
    track("GND", [a, (a[0] + d[0] / L * 1.0, a[1] + d[1] / L * 1.0)], 0.2)
if FR: frame(b, "route", "thermal vias U5/U8 exposed pads")

# ---- 5. GND via fanout for every remaining GND SMD pad ----
EXCL = [(-6.65, -9.3, 2.15, -5.4)]                         # U3 inner-ring escape (USB/SIM2)
EXCLC = [(xy(pad("U3", "79")[0]), 1.0)]                    # U3.79 SIM2_DET escape
def in_poly(x, y, poly):
    c = False
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
            c = not c
    return c

rf_nets = {n for n in ("/Modem and SIM/LTE_ANT", "/Host and flash/HOST_RF", "/Host and flash/RF_MATCH1",
                       "/Host and flash/RF_MATCH2", "/Host and flash/BLE_UFL", "/GNSS/GNSS_ANT")}
def clr_of(netname): return 0.15 if netname in rf_nets else 0.1

obst = []   # (shape, net, clearance, bbox)
def add_obst_pad(p):
    for L in (F, B):
        if p.IsOnLayer(L):
            obst.append((p.GetEffectiveShape(L), p.GetNetname(), clr_of(p.GetNetname()), p.GetBoundingBox()))
for fp in b.GetFootprints():
    for p in fp.Pads():
        add_obst_pad(p)
def add_obst_item(t):
    obst.append((t.GetEffectiveShape(t.GetLayer() if t.Type() != pcbnew.PCB_VIA_T else F), t.GetNetname(),
                 clr_of(t.GetNetname()), t.GetBoundingBox()))
vias_xy = []
for t in b.GetTracks():
    add_obst_item(t)
    if t.Type() == pcbnew.PCB_VIA_T:
        vias_xy.append(xy(t) + (TOMM(t.GetDrill()),))

KEEP = [z for fp in b.GetFootprints() for z in fp.Zones() if z.GetIsRuleArea()]
def in_keepout(x, y, rad):
    return any(z.Outline().Collide(P(x, y), mm(rad + 0.05)) for z in KEEP)
def ok_point(x, y, rad, drill):
    if in_keepout(x, y, rad): return False
    if abs(x) > BW / 2 - 0.6 or abs(y) > BH / 2 - 0.6: return False
    if in_poly(x, y, VINPOLY): return False
    for x0, y0, x1, y1 in EXCL:
        if x0 <= x <= x1 and y0 <= y <= y1: return False
    for (cx, cy), rr in EXCLC:
        if math.hypot(x - cx, y - cy) < rr: return False
    for vx, vy, vd in vias_xy:
        if math.hypot(x - vx, y - vy) < (vd + drill) / 2 + 0.25: return False
    pt = P(x, y)
    for sh, n, c, bb in obst:
        if n == "GND": continue
        need = max(rad + c, drill / 2 + 0.2) + 0.01
        if (TOMM(bb.GetLeft()) - OX - need > x or TOMM(bb.GetRight()) - OX + need < x or
                TOMM(bb.GetTop()) - OY - need > y or TOMM(bb.GetBottom()) - OY + need < y):
            continue
        if sh.Collide(pt, mm(need)): return False
    return True

def ok_seg(a, c, w):
    s = pcbnew.SEG(P(*a), P(*c))
    if any(z.Outline().Collide(s, mm(w / 2 + 0.02)) for z in KEEP): return False
    for sh, n, cl, bb in obst:
        if n == "GND": continue
        need = w / 2 + cl + 0.01
        if (TOMM(bb.GetLeft()) - OX - need > max(a[0], c[0]) or TOMM(bb.GetRight()) - OX + need < min(a[0], c[0]) or
                TOMM(bb.GetTop()) - OY - need > max(a[1], c[1]) or TOMM(bb.GetBottom()) - OY + need < min(a[1], c[1])):
            continue
        if sh.Collide(s, mm(need)): return False
    return True

def connected_already(p):
    return False

skip = {("U5", "49"), ("U8", "9"), ("U5", "32"), ("U5", "44"), ("U8", "4")}
todo = []
for fp in b.GetFootprints():
    ref = fp.GetReference()
    if ref in ("J20", "J1", "J2", "J10"): continue   # U.FL GND pads join the F.Cu pour
    for p in fp.Pads():
        if p.GetNetname() == "GND" and p.IsOnLayer(F) and (ref, p.GetNumber()) not in skip:
            todo.append(p)
failed = []
done = 0
for p in sorted(todo, key=lambda p: (p.GetParentFootprint().GetReference(), p.GetNumber())):
    c = xy(p)
    bb = p.GetBoundingBox()
    hx, hy = TOMM(bb.GetWidth()) / 2, TOMM(bb.GetHeight()) / 2
    w = max(0.12, min(0.25, min(hx, hy) * 2 * 0.8))
    placed = False
    for d, dr in ((0.4, 0.2), (0.35, 0.15)):
        rad = d / 2
        cands = []
        for k in range(24):
            ang = 2 * math.pi * k / 24
            ux, uy = math.cos(ang), math.sin(ang)
            # distance to leave the pad along this direction
            tpad = min(hx / abs(ux) if abs(ux) > 1e-6 else 1e9, hy / abs(uy) if abs(uy) > 1e-6 else 1e9)
            for extra in (0.12, 0.25, 0.45, 0.7):
                dist = tpad + rad + extra
                cands.append((dist, c[0] + ux * dist, c[1] + uy * dist))
        cands.sort()
        for dist, x, y in cands:
            if dist > 1.6: break
            if ok_point(x, y, rad, dr) and ok_seg(c, (x, y), w):
                v = via("GND", x, y, d, dr)
                track("GND", [c, (x, y)], w)
                vias_xy.append((x, y, dr))
                add_obst_item(v)
                placed = True
                break
        if placed: break
    if not placed:
        failed.append((p.GetParentFootprint().GetReference(), p.GetNumber()))
    done += 1
    if FR and done % 12 == 0: frame(b, "route", "GND fanout %d" % done)

# bottom GND lands of J20: two vias each
for p in b.FindFootprintByReference("J20").Pads():
    if p.GetNetname() == "GND" and not p.IsOnLayer(F):
        c = xy(p)
        for ox in (-0.4, 0.4):
            if ok_point(c[0] + ox, c[1], 0.2, 0.2):
                via("GND", c[0] + ox, c[1], 0.4, 0.2)
                vias_xy.append((c[0] + ox, c[1], 0.2))
print("fanout failed:", failed)
fill()
if FR: frame(b, "route", "GND fanout complete")
save(b, dst)
b.BuildConnectivity()
print("unrouted:", b.GetConnectivity().GetUnconnectedCount(True))
