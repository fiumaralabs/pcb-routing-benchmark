# Shared helpers: board-centre-relative coordinates (mm), step snapshots for frames.
import pcbnew, json, os, time, glob
WD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOARD = os.path.join(WD, "out", "c1.kicad_pcb")
CX, CY = 100.0, 100.0
T0 = float(open(os.path.join(WD, ".start_time")).read().strip())
mm = pcbnew.FromMM
L = {n: getattr(pcbnew, n.replace(".", "_")) for n in ["F.Cu", "In1.Cu", "In2.Cu", "In3.Cu", "In4.Cu", "B.Cu"]}

def P(x, y):
    return pcbnew.VECTOR2I(mm(CX + x), mm(CY + y))

def rel(v):
    return (pcbnew.ToMM(v.x) - CX, pcbnew.ToMM(v.y) - CY)

def load():
    return pcbnew.LoadBoard(BOARD)

def save(b):
    pcbnew.SaveBoard(BOARD, b)

def pad(b, ref, num):
    """Relative (x, y) of the first pad with this number."""
    return rel(b.FindFootprintByReference(ref).FindPadByNumber(str(num)).GetPosition())

def net(b, name):
    """Net by exact name or unique suffix."""
    n = b.FindNet(name)
    if n: return n
    c = [x for nm, x in b.GetNetsByName().items() if str(nm).endswith("/" + name) or str(nm) == name]
    assert len(c) == 1, (name, [x.GetNetname() for x in c])
    return c[0]

def track(b, netname, pts, w=0.127, layer="F.Cu"):
    n = net(b, netname) if isinstance(netname, str) else netname
    for a, c in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(b)
        t.SetStart(P(*a)); t.SetEnd(P(*c)); t.SetWidth(mm(w)); t.SetLayer(L[layer]); t.SetNet(n)
        b.Add(t)

def via(b, netname, x, y, d=0.3, drill=0.15):
    n = net(b, netname) if isinstance(netname, str) else netname
    v = pcbnew.PCB_VIA(b)
    v.SetPosition(P(x, y)); v.SetWidth(pcbnew.F_Cu, mm(d)); v.SetDrill(mm(drill)); v.SetNet(n)
    v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
    b.Add(v)
    return v

def snap(b, phase, step, placed=None, extra=None):
    """Save an intermediate board for the frame reel + a log.jsonl line."""
    n = len(glob.glob(os.path.join(WD, "tmp", "steps", "*.kicad_pcb"))) + 1
    pcbnew.SaveBoard(os.path.join(WD, "tmp", "steps", f"{n:04d}.kicad_pcb"), b)
    b.BuildConnectivity()
    vias = sum(1 for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T)
    if placed is None:
        placed = len(b.GetFootprints())
    d = {"frame": n, "t": round(time.time() - T0, 1), "phase": phase, "step": step, "placed": placed,
         "vias": vias, "unrouted": b.GetConnectivity().GetUnconnectedCount(False)}
    if extra: d.update(extra)
    with open(os.path.join(WD, "frames", "log.jsonl"), "a") as f:
        f.write(json.dumps(d) + "\n")
    return n

# ---- clearance checker (shapely): conservative pad bboxes, exact tracks/vias ----
from shapely.geometry import Point, LineString, box
CU = list(L.values())

class Obst:
    """Copper obstacles per layer, used to find DRC-safe spots for vias and stubs."""
    def __init__(self, b):
        self.b = b
        self.items = {l: [] for l in CU}   # layer -> [(geom, netcode)]
        self.vias = []                     # (x, y, netcode)
        for fp in b.GetFootprints():
            for p in fp.Pads():
                bb = p.GetBoundingBox()
                x0, y0 = rel(pcbnew.VECTOR2I(bb.GetLeft(), bb.GetTop())); x1, y1 = rel(pcbnew.VECTOR2I(bb.GetRight(), bb.GetBottom()))
                g = box(x0, y0, x1, y1)
                if p.GetShape(pcbnew.F_Cu) == pcbnew.PAD_SHAPE_CIRCLE:
                    g = Point((x0 + x1) / 2, (y0 + y1) / 2).buffer((x1 - x0) / 2)
                for l in CU:
                    if p.IsOnLayer(l): self.items[l].append((g, p.GetNetCode()))
        for t in b.GetTracks():
            self.add_item(t)

    def add_item(self, t):
        if t.Type() == pcbnew.PCB_VIA_T:
            x, y = rel(t.GetPosition())
            self.vias.append((x, y, t.GetNetCode()))
            g = Point(x, y).buffer(0.175)    # hole 0.075 + hole clearance 0.2 == copper 0.15 + 0.125
            for l in CU: self.items[l].append((g, t.GetNetCode()))
        else:
            a, c = rel(t.GetStart()), rel(t.GetEnd())
            self.items[t.GetLayer()].append((LineString([a, c]).buffer(pcbnew.ToMM(t.GetWidth()) / 2), t.GetNetCode()))

    def via_ok(self, x, y, nc, clr=0.11, r=0.175):
        if abs(x) > 16.5 - 0.45 or abs(y) > 15.5 - 0.45: return False
        pt = Point(x, y)
        for l in CU:
            for g, n in self.items[l]:
                if n != nc and g.distance(pt) < r + clr: return False
        return all((vx - x) ** 2 + (vy - y) ** 2 >= 0.46 ** 2 for vx, vy, n in self.vias)

    def seg_ok(self, a, c, w, layer, nc, clr=0.11):
        ls = LineString([a, c])
        return all(n == nc or g.distance(ls) >= w / 2 + clr for g, n in self.items[L[layer]])

    def add_via(self, netname, x, y):
        v = via(self.b, netname, x, y); self.add_item(v); return v

    def add_track(self, netname, pts, w=0.127, layer="F.Cu"):
        n0 = len(self.b.GetTracks())
        track(self.b, netname, pts, w, layer)
        for t in list(self.b.GetTracks())[n0:]: self.add_item(t)

    def fan(self, ref, num, prefer=None, w=0.2, dists=(0.42, 0.5, 0.6, 0.75, 0.9, 1.1, 1.4), inpad=False):
        """Stub + via for pad ref.num at the nearest free spot. prefer=(dx,dy) biases the direction. Returns via xy or None."""
        import math
        fp = self.b.FindFootprintByReference(ref)
        p = [q for q in fp.Pads() if q.GetNumber() == str(num)][0] if not hasattr(num, "GetNumber") else num
        px, py = rel(p.GetPosition()); nc = p.GetNetCode()
        if prefer is None:
            cx, cy = rel(fp.GetPosition()); prefer = (px - cx, py - cy)
        pa = math.atan2(prefer[1], prefer[0]) if (prefer[0] or prefer[1]) else 0.0
        cands = [(0.0, 0.0)] if inpad else []
        for d in dists:
            for k in sorted(range(16), key=lambda k: min(k, 16 - k)):
                a = pa + k * math.pi / 8
                cands.append((d * math.cos(a), d * math.sin(a)))
        for dx, dy in cands:
            x, y = round(px + dx, 3), round(py + dy, 3)
            if self.via_ok(x, y, nc) and ((dx == 0 and dy == 0) or self.seg_ok((px, py), (x, y), w, "F.Cu", nc)):
                if dx or dy: self.add_track(p.GetNet(), [(px, py), (x, y)], w)
                self.add_via(p.GetNet(), x, y)
                return (x, y)
        print("FAN FAILED", ref, p.GetNumber(), p.GetNetname())
        return None
