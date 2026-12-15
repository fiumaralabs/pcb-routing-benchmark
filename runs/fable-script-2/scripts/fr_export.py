# Build a Freerouting problem from the pre-routed board: signals only.
# GND/VIN/1V8 are handled by pours + scripted fanout, so their pads go netless and their copper becomes keepouts.
import pcbnew, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from shapely.geometry import LineString, Point, Polygon
b = load()
PWR = {net(b, n).GetNetCode() for n in ["GND", "VIN", "VDD_HOST_1V8"]}
RF = {n.GetNetCode() for nm, n in b.GetNetsByName().items() if "RF50" in n.GetNetClassName()}
print("rf nets", len(RF))

def keepout(layers, poly):
    z = pcbnew.ZONE(b); z.SetIsRuleArea(True); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True)
    z.SetDoNotAllowZoneFills(False); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
    ls = pcbnew.LSET()
    for l in layers: ls.AddLayer(l)
    z.SetLayerSet(ls)
    ol = z.Outline(); ol.NewOutline()
    for x, y in list(poly.exterior.coords)[:-1]: ol.Append(P(x, y).x, P(x, y).y)
    b.Add(z)

nk = 0
for t in list(b.GetTracks()):
    nc = t.GetNetCode()
    if nc in PWR:
        if t.Type() == pcbnew.PCB_VIA_T:
            x, y = rel(t.GetPosition()); keepout(CU, box(x - 0.18, y - 0.18, x + 0.18, y + 0.18))
        else:
            g = LineString([rel(t.GetStart()), rel(t.GetEnd())]).buffer(pcbnew.ToMM(t.GetWidth()) / 2 + 0.01, 2)
            keepout([t.GetLayer()], g)
        b.Remove(t); nk += 1
    elif nc in RF and t.Type() != pcbnew.PCB_VIA_T:
        keepout([pcbnew.F_Cu], LineString([rel(t.GetStart()), rel(t.GetEnd())]).buffer(0.2, 2))   # keep signals off the coplanar gap
for z in list(b.Zones()):
    if not z.GetIsRuleArea():
        ol = z.Outline()
        pts = [rel(ol.CVertex(i)) for i in range(ol.TotalVertices())]
        keepout([pcbnew.F_Cu], Polygon(pts).buffer(0.05, 1))
        b.Remove(z)
# Castellated pad centres sit ON the board edge, which Freerouting cannot reach: grow the outline by 1.5 mm for routing
# and fence the real edge (0.25 copper-to-edge) with comb keepouts that leave only the J20 pads open.
from shapely.ops import unary_union
for d in list(b.GetDrawings()):
    if d.GetLayer() == pcbnew.Edge_Cuts: b.Remove(d)
r = pcbnew.PCB_SHAPE(b); r.SetShape(pcbnew.SHAPE_T_RECT); r.SetStart(P(-18.0, -17.0)); r.SetEnd(P(18.0, 17.0))
r.SetLayer(pcbnew.Edge_Cuts); r.SetWidth(mm(0.1)); b.Add(r)
pads = []
for p in b.FindFootprintByReference("J20").Pads():
    if p.IsOnLayer(pcbnew.F_Cu):
        bb = p.GetBoundingBox(); x0, y0 = rel(pcbnew.VECTOR2I(bb.GetLeft(), bb.GetTop())); x1, y1 = rel(pcbnew.VECTOR2I(bb.GetRight(), bb.GetBottom()))
        pads.append(box(x0 - 0.03, y0 - 0.03, x1 + 0.03, y1 + 0.03))
pads = unary_union(pads)
for band in [box(-17.9, -16.9, 17.9, -15.34), box(-17.9, 15.34, 17.9, 16.9), box(-17.9, -16.9, -16.34, 16.9), box(16.34, -16.9, 17.9, 16.9)]:
    g = band.difference(pads)
    for piece in (g.geoms if hasattr(g, "geoms") else [g]):
        assert not list(piece.interiors)
        keepout(CU, piece)
n = 0
for fp in b.GetFootprints():
    for p in fp.Pads():
        if p.GetNetCode() in PWR and not (fp.GetReference() == "J20" and p.GetNumber() in ("1", "13") and p.IsOnLayer(pcbnew.In1_Cu)): p.SetNetCode(0); n += 1
# In1 = GND plane, In3 = 1V8 plane: declare them (one castellated pin each keeps the net alive) so Freerouting keeps signals off
for nm, ly in [("GND", pcbnew.In1_Cu), ("VDD_HOST_1V8", pcbnew.In3_Cu), ("GND", pcbnew.B_Cu)]:   # B.Cu too: the solder-down side stays a clean GND plane
    z = pcbnew.ZONE(b); z.SetNet(net(b, nm)); z.SetLayer(ly)
    ol = z.Outline(); ol.NewOutline()
    for x, y in [(-16.5, -15.5), (16.5, -15.5), (16.5, 15.5), (-16.5, 15.5)]: ol.Append(P(x, y).x, P(x, y).y)
    b.Add(z)
print("power copper -> keepouts:", nk, "pads made netless:", n)
os.makedirs(os.path.join(WD, "tmp", "fr"), exist_ok=True)
pcbnew.SaveBoard(os.path.join(WD, "tmp", "fr", "c1.kicad_pcb"), b)
ok = pcbnew.ExportSpecctraDSN(b, os.path.join(WD, "tmp", "fr", "c1.dsn"))
print("dsn export", ok)
# DSN patches: protect pre-routes, In1/In3 are planes (no routing), via land 0.35 so routes honour KiCad's 0.2 hole clearance
import re
p = os.path.join(WD, "tmp", "fr", "c1.dsn"); s = open(p).read()
s = s.replace("(type route))", "(type protect))")
for ly in ["In1.Cu", "In3.Cu", "B.Cu"]:
    s, k = re.subn(r"(\(layer %s\s*\(type )signal" % re.escape(ly), r"\1power", s); assert k == 1, ly
a = s.index('(padstack "Via[0-5]_300:150_um"'); e = s.index("(padstack", a + 10)
s = s[:a] + s[a:e].replace(" 300))", " 350))") + s[e:]
open(p, "w").write(s)
print("dsn patched")
