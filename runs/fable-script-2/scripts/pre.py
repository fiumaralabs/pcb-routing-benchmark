# Scripted critical routing: RF (coplanar, no vias), buck loop, VIN pour, VDD stubs, GND/power fanout vias.
import pcbnew, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import shutil
shutil.copy(os.path.join(WD, "tmp", "placed.kicad_pcb"), BOARD)   # idempotent: always start from the placed board
b = load(); o = Obst(b)
pp = lambda r, n: pad(b, r, n)
pn = lambda r, n: b.FindFootprintByReference(r).FindPadByNumber(str(n)).GetNet()

def T(ref, num, pts, w, step, layer="F.Cu", check=True):
    n = pn(ref, num)
    if check:
        for a, c in zip(pts, pts[1:]):
            if not o.seg_ok(a, c, w, layer, n.GetNetCode()): print("CLEARANCE?", step, a, c)
    o.add_track(n, pts, w, layer)
    snap(b, "route", step)

def F(ref, num, step=None, **kw):
    r = o.fan(ref, num, **kw)
    snap(b, "route", step or f"fanout via {ref}.{num} ({pn(ref, num).GetNetname()})")
    return r

RW = 0.199
# --- RF: straight F.Cu coplanar runs, no vias
T("J1", 1, [pp("J1", 1), pp("U3", 35)], RW, "RF: LTE_ANT U3.35 -> J1 (straight, F.Cu)")
T("J10", 1, [pp("J10", 1), pp("U10", "B9")], RW, "RF: GNSS_ANT U10.B9 -> J10")
xr = pp("U5", 31)[0]
T("U5", 31, [pp("U5", 31), pp("L4", 1)], RW, "RF: HOST_RF U5.31 -> L4")
T("L4", 2, [pp("L4", 2), pp("L5", 1)], RW, "RF: match node 1 L4 -> L5")
T("C40", 1, [(xr, pp("C40", 1)[1]), pp("C40", 1)], RW, "RF: shunt C40 tap")
T("L5", 2, [pp("L5", 2), pp("L6", 1)], RW, "RF: match node 2 L5 -> L6")
T("C41", 1, [(xr, pp("C41", 1)[1]), pp("C41", 1)], RW, "RF: shunt C41 tap")
T("L6", 2, [pp("L6", 2), pp("J2", 1)], RW, "RF: BLE_UFL L6 -> J2")
T("C42", 1, [(xr, pp("C42", 1)[1]), pp("C42", 1)], RW, "RF: shunt C42 tap")

# --- buck: tight VIN -> U1 -> L1 -> C9 loop on F.Cu
x2, y2 = pp("U1", 2)
T("U1", 2, [pp("C8", 1), (x2, 6.05), (x2, y2)], 0.3, "buck: C8 -> U1.VIN")
x4, y4 = pp("U1", 4)
T("U1", 4, [(x2, y2), (x2, y2 + 0.47), (x4, y2 + 0.97), (x4, y4)], 0.2, "buck: U1.VIN -> U1.EN")
T("U1", 5, [pp("U1", 5), pp("L1", 1)], 0.3, "buck: SW U1 -> L1")
T("U1", 1, [pp("U1", 1), pp("C8", 2)], 0.25, "buck: U1.GND -> C8.GND")
x9, y9 = pp("C9", 1); xl, yl = pp("L1", 2)
T("L1", 2, [(xl, yl), (x9 - 0.45, yl), (x9, y9)], 0.5, "buck: L1 -> C9 (1V8 out)")
x6, y6 = pp("U1", 6)
T("U1", 6, [(x6, y6), (-10.52, y6), (-10.52, y9 - 0.3), (x9 - 0.2, y9)], 0.15, "buck: FB sense U1.6 -> C9")

# --- crystals: short direct F.Cu
x, y = pp("U5", 35); a = pp("Y1", 3)
T("U5", 35, [(x, y), (x, 5.4), (a[0] + 0.4, a[1] + 0.33)], 0.127, "xtal 32M: XC2")
x, y = pp("U5", 34); a = pp("Y1", 1)
T("U5", 34, [(x, y), (x, 5.35), (x + 0.25, 5.1), (10.45, 5.1), (10.65, 4.9), (10.65, a[1] + 0.25), (a[0] + 0.4, a[1])], 0.127, "xtal 32M: XC1")
x, y = pp("U5", 1); a = pp("Y2", 1)
T("U5", 1, [(x, y), (x, 12.75), (a[0] + 0.3, 12.75)], 0.127, "xtal 32k: XL1")
x, y = pp("U5", 2); c = pp("Y2", 2)
T("U5", 2, [(x, y), (x, 13.05), (x - 0.8, 13.85), (5.6, 13.85), (5.0, 13.25), (c[0] + 0.3, 13.25)], 0.127, "xtal 32k: XL2")

# --- host supply pins to their caps (F.Cu), GND pins to EP
x, y = pp("U5", 48)
T("U5", 48, [(x, y), (7.75, y), (7.42, y - 0.33), (7.42, 6.1)], 0.2, "VDD: U5.48 -> C32")
T("U5", 47, [(8.05, y), (8.05, pp("U5", 47)[1])], 0.2, "VDD: U5.47 = U5.48")
x, y = pp("U5", 36)
T("U5", 36, [(x, y), (x, 5.52), (7.62, 5.52), (7.32, 5.82)], 0.15, "VDD: U5.36 -> C32")
T("U5", 10, [pp("U5", 10), pp("C34", 1)], 0.2, "VDD: U5.10 -> C34")
x, y = pp("U5", 32); T("U5", 32, [(x, y), (x, y + 0.9)], 0.2, "GND: U5.32 -> EP")
x, y = pp("U5", 44); T("U5", 44, [(x, y), (x + 0.9, y)], 0.2, "GND: U5.44 -> EP")
x, y = pp("U5", 33); T("U5", 33, [(x, y), (x, 5.47)], 0.15, "DECA: U5.33 stub"); o.add_via(pn("U5", 33), x, 5.47); snap(b, "route", "DECA: U5.33 via")
T("U8", 8, [pp("U8", 8), pp("C43", 1)], 0.25, "VDD: U8.8 -> C43")
x, y = pp("U8", 4); T("U8", 4, [(x, y), (x + 1.4, y)], 0.3, "GND: U8.4 -> EP")
T("U10", "B1", [pp("U10", "B1"), pp("C81", 1)], 0.2, "VDD: U10.B1 -> C81")

# --- GND vias in thermal pads
X5, Y5 = rel(b.FindFootprintByReference("U5").GetPosition())
for dx, dy in [(-1.3, -1.3), (1.3, -1.3), (0, 0), (-1.3, 1.3), (1.3, 1.3)]:
    o.add_via("GND", X5 + dx, Y5 + dy)
snap(b, "route", "GND: U5 EP vias")
X8, Y8 = rel(b.FindFootprintByReference("U8").GetPosition())
for dx, dy in [(-0.9, -1.1), (0.9, -1.1), (-0.9, 1.1), (0.9, 1.1)]:
    o.add_via("GND", X8 + dx, Y8 + dy)
snap(b, "route", "GND: U8 EP vias")
for n in range(89, 95):
    x, y = pp("U3", n); o.add_via("GND", x, y)
snap(b, "route", "GND: modem centre pad vias")

# --- fanout vias: VDD_HOST_1V8 -> In3 plane, cap GND pads -> In1 plane
for ref, num, kw in [("C9", 1, dict(prefer=(1, 0.3))), ("C9", 1, dict(prefer=(1, -1))), ("C30", 1, {}), ("C31", 1, dict(prefer=(0, -1))),
                     ("C32", 1, dict(prefer=(0, -1))), ("C33", 1, dict(prefer=(0, -1))), ("C34", 1, dict(prefer=(0, 1))), ("C43", 1, {}),
                     ("C80", 1, dict(prefer=(0, 1))), ("C81", 1, dict(prefer=(0, 1))), ("U10", "J4", dict(prefer=(1, 0), w=0.15)),
                     ("U5", 22, dict(prefer=(1, 0), w=0.15, dists=(0.75, 0.85, 0.95))), ("R27", 1, {}), ("R30", 1, {}), ("R31", 1, {}),
                     ("R32", 1, {}), ("R34", 1, {}), ("R90", 1, dict(prefer=(0, -1))), ("R91", 1, dict(prefer=(0, -1)))]:
    F(ref, num, **kw)
for ref in ["C1", "C5", "C7", "C6", "C4", "C8", "C9", "C22", "C30", "C31", "C32", "C33", "C34", "C35", "C36", "C37", "C39", "C43",
            "C40", "C41", "C42", "C80", "C81"]:
    F(ref, 2)
for ref, kw in [("C2", dict(prefer=(-1, 0), w=0.4, dists=(0.5, 0.7, 1.2))), ("C2", dict(prefer=(1, 0), w=0.4, dists=(0.5, 0.7, 1.2))),
                ("C3", dict(prefer=(-1, 0), w=0.4, dists=(0.5, 0.7, 1.2))), ("C3", dict(prefer=(1, 0), w=0.4, dists=(0.5, 0.7, 1.2))),
                ("Y1", {}), ("U1", dict())]:
    F(ref, 2 if ref != "U1" else 3, **kw)
F("Y1", 4)
for j, vs in [("J1", [(-13.0, -12.62), (-13.0, -8.18), (-14.4, -12.1), (-14.4, -8.7)]), ("J2", [(8.88, -1.735), (13.36, -1.735), (9.645, -3.08), (12.595, -3.08)]),
              ("J10", [(8.71, -12.1), (13.19, -12.1), (9.475, -13.45), (12.425, -13.45)])]:
    # U.FL shield pads sit inside the footprint's F.Cu keepout: pour meets their outer edges, vias go just outside
    for x, y in vs:
        if o.via_ok(x, y, net(b, "GND").GetNetCode()): o.add_via("GND", x, y)
        else: print("UFL via blocked", j, x, y)
    snap(b, "route", f"GND: {j} shield vias")

# --- SIM filter caps: own GND via each (the autorouted SIM lines otherwise cut their pour patches off)
for ref in ["C24", "C25", "C28", "C29"] if os.environ.get("SIMFAN", "1") == "1" else []:
    F(ref, 2)

# --- GND via fence along the RF50 traces, placed BEFORE autorouting so signal tracks/vias stay out of the RF corridor
import math
from shapely.geometry import Polygon
from shapely.ops import unary_union
SKIP = os.environ.get("FENCE_SKIP", "HOST_RF,RF_MATCH1,RF_MATCH2").split(",")   # knob: nets left unfenced (fence vias next to U5 wall in its pins: the autorouter then leaves nets open)
FENCE = 1.1     # min spacing between a fence via and any other via (lambda/20 at 2.4 GHz is ~3 mm)
cu = unary_union([g for g, n in o.items[pcbnew.F_Cu]])
ring = lambda c: [rel(c.CPoint(j)) for j in range(c.PointCount())]
noVia = unary_union([Polygon(ring(z.Outline().Outline(0))) for fp in b.GetFootprints() for z in fp.Zones()
                     if z.GetIsRuleArea() and z.GetDoNotAllowVias()])      # U.FL keepouts
rf = [t for t in b.GetTracks() if t.Type() != pcbnew.PCB_VIA_T and "RF50" in t.GetNetClassName()]
rfg = unary_union([LineString([rel(t.GetStart()), rel(t.GetEnd())]) for t in rf])
gc = net(b, "GND").GetNetCode(); nf = 0
for t in sorted(rf, key=lambda t: -t.GetLength()):
    (ax, ay), (bx, by) = rel(t.GetStart()), rel(t.GetEnd()); ln = math.hypot(bx - ax, by - ay)
    ux, uy = (bx - ax) / ln, (by - ay) / ln
    if t.GetNetname().split("/")[-1] in SKIP: continue
    for i in range(int(ln / 0.25) + 1):
        for side in (1, -1):
            for off in (0.65, 0.8, 0.95):
                x, y = round(ax + ux * i * 0.25 - uy * off * side, 3), round(ay + uy * i * 0.25 + ux * off * side, 3); pt = Point(x, y)
                if (o.via_ok(x, y, gc) and cu.distance(pt) >= 0.3 and noVia.distance(pt) >= 0.2 and rfg.distance(pt) >= 0.6
                        and all((vx - x) ** 2 + (vy - y) ** 2 >= FENCE ** 2 for vx, vy, vn in o.vias)):
                    o.add_via("GND", x, y); nf += 1
                    print("fence via", t.GetNetname().split("/")[-1], x, y)
                    break
snap(b, "route", f"RF: GND via fence along the coplanar antenna traces ({nf} vias)")

# --- VIN pour on F.Cu (J20.6/7 -> bulk caps -> modem VBAT pins -> buck input)
def zone(netname, layers, pts, prio=0, clr=0.15, name=""):
    z = pcbnew.ZONE(b); z.SetNet(net(b, netname)); ls = pcbnew.LSET()
    for l in layers: ls.AddLayer(L[l])
    z.SetLayerSet(ls); z.SetAssignedPriority(prio); z.SetLocalClearance(mm(clr)); z.SetMinThickness(mm(0.2))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL); z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    z.SetZoneName(name)
    ol = z.Outline(); ol.NewOutline()
    for x, y in pts: ol.Append(P(x, y).x, P(x, y).y)
    b.Add(z); return z
zone("VIN", ["F.Cu"], [(-16.3, -2.4), (-14.85, -2.4), (-14.85, -1.42), (-8.97, -1.42), (-8.97, 0.32), (-11.0, 0.32), (-11.0, 1.47), (-10.95, 1.47), (-10.95, 2.4),
                       (-11.95, 2.4), (-11.95, 5.2), (-12.4, 5.2), (-12.4, 6.05), (-13.55, 6.05), (-13.55, 5.2), (-12.72, 5.2), (-12.72, 2.4),
                       (-14.75, 2.4), (-14.75, 0.32), (-15.5, 0.32), (-15.5, 0.0), (-16.3, 0.0)], prio=2, name="VIN")
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
snap(b, "pour", "VIN pour F.Cu: J20 -> bulk caps -> modem VBAT -> buck")
save(b)
print("tracks", len(b.GetTracks()))
