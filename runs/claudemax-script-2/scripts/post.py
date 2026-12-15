"""Import Freerouting session, clean up, add GND pours + stitching, save out/c1.kicad_pcb."""
import sys, math
sys.path.insert(0, '/benchmark/runs/claudemax-script-2/scripts')
from common import *

src, ses, dst = sys.argv[1:4]
b = pcbnew.LoadBoard(src)
if ses != '-':
    assert pcbnew.ImportSpecctraSES(b, ses)
NET = {n.GetNetname(): n for n in b.GetNetsByNetcode().values()}
GND = NET['GND']
COPPER = [pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.In3_Cu, pcbnew.In4_Cu, pcbnew.B_Cu]

def counts():
    t = list(b.GetTracks())
    return sum(1 for x in t if x.Type() == pcbnew.PCB_VIA_T)

snap(b, 'route', 'Freerouting session imported' if ses != '-' else 'routed copper (Freerouting + A* fix-up)', placed=78, unrouted=None)

# 1. router neck-downs below the 0.1 mm minimum
for t in b.GetTracks():
    if t.Type() == pcbnew.PCB_TRACE_T and t.GetWidth() < MM(0.1):
        t.SetWidth(MM(0.1))

# 1b. silkscreen: 0201/0402 module -> no room for designators; refs stay on F.Fab (assembly drawing)
for f in b.GetFootprints():
    r = f.Reference()
    if r.GetLayer() == pcbnew.F_SilkS:
        r.SetVisible(False)

# 2. layers back to signal type for KiCad (planes are real zones)
b.SetLayerType(pcbnew.In1_Cu, pcbnew.LT_SIGNAL)
b.SetLayerType(pcbnew.In3_Cu, pcbnew.LT_SIGNAL)

# 3. GND pours on the remaining copper
def zone(net, layer, pts, prio=0, clearance=0.15, name=''):
    z = pcbnew.ZONE(b)
    z.SetLayer(layer); z.SetNet(net); z.SetAssignedPriority(prio)
    z.SetLocalClearance(MM(clearance)); z.SetMinThickness(MM(0.15))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    z.SetZoneName(name)
    ol = z.Outline(); ol.NewOutline()
    for x, y in pts:
        ol.Append(MM(OX + x), MM(OY + y))
    b.Add(z)
BOARD = [(-16.5, -15.5), (16.5, -15.5), (16.5, 15.5), (-16.5, 15.5)]
for layer, nm in [(pcbnew.F_Cu, 'F.Cu GND pour (GCPW ground)'), (pcbnew.B_Cu, 'B.Cu GND pour'),
                  (pcbnew.In2_Cu, 'In2 GND fill'), (pcbnew.In4_Cu, 'In4 GND fill')]:
    zone(GND, layer, BOARD, prio=0, name=nm)
filler = pcbnew.ZONE_FILLER(b)
filler.Fill(b.Zones())
snap(b, 'pour', 'GND pours F.Cu/In2/In4/B.Cu', placed=78, unrouted=None)

# 4. stitching vias: free spots only (explicit geometry: pads/courtyards/keepouts bbox, track and via distance)
b.GetDesignSettings().m_TentViasFront = True
b.GetDesignSettings().m_TentViasBack = True
def bbox(bb, m=0.0):
    (x0, y0), (x1, y1) = rel(bb.GetOrigin()), rel(bb.GetEnd())
    return (min(x0, x1) - m, min(y0, y1) - m, max(x0, x1) + m, max(y0, y1) + m)
BLOCK = []
SOFT = []      # courtyards: no stitching vias under parts, but the RF fence may enter them
for f in b.GetFootprints():
    for p in f.Pads():
        BLOCK.append(bbox(p.GetBoundingBox(), 0.36))
    if f.GetReference() != 'J20':
        cy = f.GetCourtyard(pcbnew.F_CrtYd)
        if cy.OutlineCount():
            SOFT.append(bbox(cy.BBox(), 0.05))
    for z in f.Zones():
        BLOCK.append(bbox(z.GetBoundingBox(), 0.25))
for z in b.Zones():
    if z.GetNetname() == 'VIN':
        BLOCK.append(bbox(z.GetBoundingBox(), 0.3))
def segs():
    out = []
    for t in b.GetTracks():
        if t.Type() == pcbnew.PCB_TRACE_T and t.GetNetCode() != GND.GetNetCode():
            (x0, y0), (x1, y1) = rel(t.GetStart()), rel(t.GetEnd())
            out.append((x0, y0, x1, y1, pcbnew.ToMM(t.GetWidth())/2))
    return out
SEGS = segs()
VIAS = [rel(t.GetPosition()) for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T]
def dseg(px, py, x0, y0, x1, y1):
    dx, dy = x1 - x0, y1 - y0
    L2 = dx*dx + dy*dy
    u = 0 if L2 == 0 else max(0, min(1, ((px - x0)*dx + (py - y0)*dy)/L2))
    return math.hypot(px - x0 - u*dx, py - y0 - u*dy)
def items_near(x, y, r=0.3, soft=True):
    for (a, c, e, g) in BLOCK + (SOFT if soft else []):
        if a <= x <= e and c <= y <= g:
            return True
    for (x0, y0, x1, y1, hw) in SEGS:
        if dseg(x, y, x0, y0, x1, y1) < r + hw:
            return True
    for (vx, vy) in VIAS:
        if math.hypot(vx - x, vy - y) < 0.5:
            return True
    return False

def add_via(x, y):
    v = pcbnew.PCB_VIA(b)
    v.SetPosition(P(x, y)); v.SetWidth(MM(0.3)); v.SetDrill(MM(0.15))
    v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); v.SetNet(GND)
    b.Add(v)
    VIAS.append((x, y))

def try_via(x, y, r=0.3, soft=True):
    if abs(x) > 15.95 or abs(y) > 14.95:
        return False
    if items_near(x, y, r, soft):
        return False
    add_via(x, y)
    return True

n0 = counts()
# 4a. along the RF lines, both sides, ~0.9 mm pitch, 0.55 mm off centre (0.15 gap + via ring)
rf = [t for t in b.GetTracks() if t.Type() == pcbnew.PCB_TRACE_T and 'RF50' in t.GetNetClassName()]
for t in rf:
    (x0, y0), (x1, y1) = rel(t.GetStart()), rel(t.GetEnd())
    L = math.hypot(x1 - x0, y1 - y0)
    if L < 1e-6:
        continue
    nx, ny = -(y1 - y0)/L, (x1 - x0)/L
    k = max(1, int(L/0.9))
    for i in range(k + 1):
        s = i/k
        for side in (-1, 1):
            try_via(x0 + (x1 - x0)*s + side*nx*0.55, y0 + (y1 - y0)*s + side*ny*0.55, r=0.3, soft=False)
print('fence vias', counts() - n0)
snap(b, 'pour', 'RF via fence', placed=78, unrouted=None)
# 4b. perimeter + open-area grid, 1.5 mm pitch
for i in range(-21, 22):
    for j in range(-20, 21):
        try_via(i*0.75, j*0.75, r=0.32) if (i + j) % 2 == 0 and (abs(i*0.75) > 14.5 or abs(j*0.75) > 13.5 or (i % 2 == 0 and j % 2 == 0)) else None
print('stitching vias added', counts() - n0)
filler.Fill(b.Zones())
snap(b, 'pour', 'GND stitching grid', placed=78, unrouted=None)
pcbnew.SaveBoard(dst, b)
print('vias', counts())
