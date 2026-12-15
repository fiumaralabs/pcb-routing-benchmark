"""GND pours on F/In2/In3/B, candidate GND stitching vias (RF fences + perimeter)."""
import sys, math; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *
b = pcbnew.LoadBoard(PCB)
nets = b.GetNetsByName(); GND = nets['GND']
RECT = [(-16.5, -15.5), (16.5, -15.5), (16.5, 15.5), (-16.5, 15.5)]
def zone(layer, prio):
    z = pcbnew.ZONE(b); z.SetLayer(layer); z.SetNet(GND)
    o = z.Outline(); o.NewOutline()
    for x, y in RECT: o.Append(mm(OX + x), mm(OY + y))
    z.SetAssignedPriority(prio); z.SetLocalClearance(mm(0.1)); z.SetMinThickness(mm(0.1))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
    z.SetThermalReliefGap(mm(0.15)); z.SetThermalReliefSpokeWidth(mm(0.2))
    b.Add(z)
for z in list(b.Zones()):
    if z.GetLayer() in (pcbnew.F_Cu, pcbnew.In2_Cu, pcbnew.In3_Cu, pcbnew.B_Cu): b.Remove(z)
for l in (pcbnew.F_Cu, pcbnew.In2_Cu, pcbnew.In3_Cu, pcbnew.B_Cu): zone(l, 0)
step = sys.argv[1] if len(sys.argv) > 1 else 'all'

def via(x, y):
    v = pcbnew.PCB_VIA(b); v.SetPosition(P(x, y)); v.SetWidth(mm(0.3)); v.SetDrill(mm(0.15))
    v.SetNet(GND); v.SetViaType(pcbnew.VIATYPE_THROUGH); b.Add(v)

# fence both sides of every RF50 track, every 0.6 mm, 0.45 mm off centre
cands = []
for t in b.GetTracks():
    if t.Type() != pcbnew.PCB_TRACE_T or t.GetNetClassName() != 'RF50': continue
    (x0, y0), (x1, y1) = rel(t.GetStart()), rel(t.GetEnd())
    L = math.hypot(x1 - x0, y1 - y0)
    if L < 1e-6: continue
    nx, ny = -(y1 - y0) / L, (x1 - x0) / L
    n = max(1, int(L / 0.6))
    for i in range(n + 1):
        px, py = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n
        for s in (1, -1):
            cands.append((px + s * 0.5 * nx, py + s * 0.5 * ny))
# perimeter ring just inside the castellations
for i in range(-26, 27):
    cands += [(i * 0.6, -13.85), (i * 0.6, 13.85)]
for i in range(-22, 23):
    cands += [(-14.85, i * 0.6), (14.85, i * 0.6)]
# obstacles: every copper item, checked with its real shape on every copper layer
CU = [pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.In3_Cu, pcbnew.In4_Cu, pcbnew.B_Cu]
obst = []
for t in b.GetTracks():
    for l in CU:
        if t.IsOnLayer(l):
            gnd_via = t.Type() == pcbnew.PCB_VIA_T and t.GetNetname() == 'GND'
            obst.append((t.GetEffectiveShape(l), t.GetBoundingBox(), 0.36 if gnd_via else 0.29))
            if t.Type() == pcbnew.PCB_VIA_T: break
for f in b.GetFootprints():
    for p in f.Pads():
        for l in CU:
            if p.IsOnLayer(l):
                obst.append((p.GetEffectiveShape(l), p.GetBoundingBox(), 0.29)); break
keep = []
for f in b.GetFootprints():
    if f.GetReference() in ('J1', 'J2', 'J10'):
        bb = f.GetCourtyard(pcbnew.F_CrtYd).BBox(); keep.append((rel(bb.GetOrigin()), rel(bb.GetEnd())))
kept = []
for x, y in cands:
    if abs(x) > 15.9 or abs(y) > 14.9: continue
    if any(math.hypot(x - a, y - c) < 0.55 for a, c in kept): continue
    if any(a[0] - 0.2 < x < e[0] + 0.2 and a[1] - 0.2 < y < e[1] + 0.2 for a, e in keep): continue
    pt = P(x, y); bad = False
    for shp, bb, r in obst:
        bb2 = pcbnew.BOX2I(bb.GetOrigin(), bb.GetSize()); bb2.Inflate(mm(r))
        if bb2.Contains(pt) and shp.Collide(pt, mm(r)): bad = True; break
    if not bad: kept.append((x, y)); via(x, y)
print('stitch vias', len(kept))
import json; json.dump(kept, open(W + '/out/stitch.json', 'w'))
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(PCB, b)
