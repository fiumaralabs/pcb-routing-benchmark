# Post-route clean-up: via drills, neck-down widths, EP tie-ins, GND pours, RF stitching.
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from common import *

src, dst = sys.argv[1], sys.argv[2]
FR = "frames" in sys.argv
b = load(src)
# reference designators to F.Fab (no room for legible silk at 0201 density); done before any Remove()
for fp in b.GetFootprints():
    fp.Reference().SetLayer(pcbnew.F_Fab)
TOMM = pcbnew.ToMM
F, B = pcbnew.F_Cu, pcbnew.B_Cu
def xy(item):
    v = item.GetPosition(); return (TOMM(v.x) - OX, TOMM(v.y) - OY)
def pad(ref, num):
    return [p for p in b.FindFootprintByReference(ref).Pads() if p.GetNumber() == num][0]

# 1. explicit via drills (SES import leaves "netclass default" drills unset)
for t in b.GetTracks():
    if t.Type() == pcbnew.PCB_VIA_T and t.GetDrill() <= 0:
        t.SetDrill(mm(0.15) if t.GetWidth(F) < mm(0.38) else mm(0.2))
# 2. Freerouting neck-downs below the 0.1 mm minimum
for t in b.GetTracks():
    if t.Type() == pcbnew.PCB_TRACE_T and t.GetWidth() < mm(0.1):
        t.SetWidth(mm(0.1))
# 3. GND pin -> exposed pad tie-ins: straight in, perpendicular to the pad row
fix = {("U5", "32"): (0, 1.0), ("U5", "44"): (1.0, 0), ("U8", "4"): (1.45, 0)}
for (ref, num), (dx, dy) in fix.items():
    c = pad(ref, num).GetPosition()
    for t in b.GetTracks():
        if t.Type() == pcbnew.PCB_TRACE_T and t.GetNetname() == "GND" and t.GetLayer() == F:
            if t.GetStart() == c or t.GetEnd() == c:
                if t.GetLength() > mm(0.9) and t.GetLength() < mm(1.1):
                    t.SetStart(c); t.SetEnd(c + pcbnew.VECTOR2I(mm(dx), mm(dy)))
if FR: frame(b, "route", "post: via drills, neck-downs, EP tie-ins")

# 4. GND pours on F.Cu, In2, In3, B.Cu (In1/In4 already solid GND)
E = 0.3
BOARD = [(-BW/2 + E, -BH/2 + E), (BW/2 - E, -BH/2 + E), (BW/2 - E, BH/2 - E), (-BW/2 + E, BH/2 - E)]
def zone(layer, name, conn, clr=0.15, minw=0.2, prio=0):
    z = pcbnew.ZONE(b)
    z.SetLayer(layer); z.SetNet(b.FindNet("GND"))
    ol = z.Outline(); ol.NewOutline()
    for x, y in BOARD: ol.Append(mm(OX + x), mm(OY + y))
    z.SetAssignedPriority(prio); z.SetLocalClearance(mm(clr)); z.SetMinThickness(mm(minw))
    z.SetPadConnection(conn); z.SetThermalReliefGap(mm(0.2)); z.SetThermalReliefSpokeWidth(mm(0.2))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS); z.SetZoneName(name)
    b.Add(z)
for z in list(b.Zones()):
    if z.GetZoneName() in ("GND_F", "GND_In2", "GND_In3", "GND_B"):
        b.Remove(z)
for L, name, clr in ((F, "GND_F", 0.15), (pcbnew.In2_Cu, "GND_In2", 0.2), (pcbnew.In3_Cu, "GND_In3", 0.2),
                     (B, "GND_B", 0.2)):   # F.Cu solid: U.FL GND pads sit in a keepout, castellations at the edge
    zone(L, name, pcbnew.ZONE_CONNECTION_FULL, clr=clr)
for z in b.Zones():   # stale pre-route fills off, then pour layer by layer
    z.UnFill()
for L in (F, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.In3_Cu, pcbnew.In4_Cu, B):   # pour layer by layer
    zs = [z for z in b.Zones() if z.GetLayer() == L]
    pcbnew.ZONE_FILLER(b).Fill(zs)
    if FR: frame(b, "pour", "pour " + b.GetLayerName(L) + ": " + ", ".join(z.GetZoneName() for z in zs))

# 5. GND stitching along the RF50 feeds and around the U.FL connectors
RF = ("/Modem and SIM/LTE_ANT", "/Host and flash/HOST_RF", "/Host and flash/RF_MATCH1",
      "/Host and flash/RF_MATCH2", "/Host and flash/BLE_UFL", "/GNSS/GNSS_ANT")
KEEP = [z for fp in b.GetFootprints() for z in fp.Zones() if z.GetIsRuleArea()]
obst = []
for fp in b.GetFootprints():
    for p in fp.Pads():
        if p.GetNetname() != "GND":
            for L in (F, B, pcbnew.In2_Cu, pcbnew.In3_Cu):
                if p.IsOnLayer(L): obst.append((p.GetEffectiveShape(L), p.GetNetname()))
vxy = []
for t in b.GetTracks():
    if t.Type() == pcbnew.PCB_VIA_T:
        vxy.append(xy(t))
    if t.GetNetname() != "GND":
        L = t.GetLayer() if t.Type() != pcbnew.PCB_VIA_T else F
        obst.append((t.GetEffectiveShape(L), t.GetNetname()))
fpoly = [z for z in b.Zones() if z.GetZoneName() == "GND_F"][0].GetFilledPolysList(F)
def ok(x, y, rad=0.2, drill=0.2):
    if abs(x) > BW / 2 - 0.7 or abs(y) > BH / 2 - 0.7: return False
    pt = P(x, y)
    if not fpoly.Contains(pt): return False                     # must land in F.Cu GND copper
    if any(z.Outline().Collide(pt, mm(rad + 0.05)) for z in KEEP): return False
    if any(math.hypot(x - vx, y - vy) < 0.75 for vx, vy in vxy): return False
    for sh, n in obst:
        c = 0.15 if n in RF else 0.1
        if sh.Collide(pt, mm(max(rad + c, drill / 2 + 0.2) + 0.02)): return False
    return True
added = 0
segs = [t for t in b.GetTracks() if t.Type() == pcbnew.PCB_TRACE_T and t.GetNetname() in RF]
for t in segs:
    (x0, y0), (x1, y1) = xy_s = ((TOMM(t.GetStart().x) - OX, TOMM(t.GetStart().y) - OY),
                                 (TOMM(t.GetEnd().x) - OX, TOMM(t.GetEnd().y) - OY))
    L = math.hypot(x1 - x0, y1 - y0)
    if L < 0.05: continue
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    n = max(1, int(L / 0.8) + 1)
    for i in range(n + 1):
        s = min(L, i * 0.8)
        for side in (-1, 1):
            for off in (0.6, 0.75, 0.9):
                x = x0 + ux * s - uy * off * side; y = y0 + uy * s + ux * off * side
                if ok(x, y):
                    v = pcbnew.PCB_VIA(b); v.SetViaType(pcbnew.VIATYPE_THROUGH)
                    v.SetPosition(P(x, y)); v.SetWidth(mm(0.4)); v.SetDrill(mm(0.2))
                    v.SetNet(b.FindNet("GND")); b.Add(v); vxy.append((x, y)); added += 1
                    break
# ring of vias around each U.FL body (outside its keepout)
for ref in ("J1", "J2", "J10"):
    c = xy(b.FindFootprintByReference(ref))
    for k in range(16):
        a = 2 * math.pi * k / 16
        for r in (2.6, 2.9, 3.2):
            x, y = c[0] + r * math.cos(a), c[1] + r * math.sin(a)
            if ok(x, y):
                v = pcbnew.PCB_VIA(b); v.SetViaType(pcbnew.VIATYPE_THROUGH)
                v.SetPosition(P(x, y)); v.SetWidth(mm(0.4)); v.SetDrill(mm(0.2))
                v.SetNet(b.FindNet("GND")); b.Add(v); vxy.append((x, y)); added += 1
                break
print("stitching vias:", added)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
if FR: frame(b, "pour", "RF stitching vias + refill")
save(b, dst)
b.BuildConnectivity()
print("unrouted:", b.GetConnectivity().GetUnconnectedCount(True))
