"""Move router vias so via holes keep 0.2 mm to other-net copper (Freerouting only knows copper
clearance). Each violating via tries nearby positions; the dragged track ends must stay legal too.
legalize.py in.kicad_pcb out.kicad_pcb"""
import math, sys
import pcbnew
from common import *

CU = [pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.In3_Cu, pcbnew.In4_Cu, pcbnew.B_Cu]
M = 0.008                                  # safety margin, mm
HOLE = mm(0.075 + 0.2 + M)                 # via centre -> other copper edge (hole rule)
VV = mm(0.075 + 0.2 + 0.15 + M)            # via centre -> other via centre
CLR = mm(0.1 + M)


def pt_seg(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    L2 = dx * dx + dy * dy
    t = 0 if L2 == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L2))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def seg_seg(a, b, c, d):
    def ccw(p, q, r):
        return (r[1] - p[1]) * (q[0] - p[0]) - (q[1] - p[1]) * (r[0] - p[0])
    if (ccw(a, c, d) > 0) != (ccw(b, c, d) > 0) and (ccw(a, b, c) > 0) != (ccw(a, b, d) > 0):
        return 0
    return min(pt_seg(*a, *c, *d), pt_seg(*b, *c, *d), pt_seg(*c, *a, *b), pt_seg(*d, *a, *b))


class Board:
    def __init__(self, board):
        self.b = board
        self.tracks = self.all_tracks = [t for t in board.GetTracks() if t.GetClass() == "PCB_TRACK"]
        self.vias = self.all_vias = [t for t in board.GetTracks() if t.GetClass() == "PCB_VIA"]
        self.pads = self.all_pads = []
        for fp in board.GetFootprints():
            for p in fp.Pads():
                for L in CU:
                    if p.IsOnLayer(L):
                        self.pads.append((p.GetNetCode(), L, p.GetEffectiveShape(L), p.GetBoundingBox(),
                                          mm(0.15) if p.GetNetClassName().startswith("RF50") else 0))

    def near(self, bb_items, x, y, r):
        return [it for it in bb_items if it[0] - r <= x <= it[2] + r and it[1] - r <= y <= it[3] + r]

    def localize(self, v, r=mm(2.0)):
        c = v.GetPosition()
        def nearseg(t):
            a, b = t.GetStart(), t.GetEnd()
            return not (min(a.x, b.x) - r > c.x or max(a.x, b.x) + r < c.x or min(a.y, b.y) - r > c.y or max(a.y, b.y) + r < c.y)
        self._tracks = [t for t in self.all_tracks if nearseg(t)]
        self._vias = [o for o in self.all_vias if abs(o.GetPosition().x - c.x) < r and abs(o.GetPosition().y - c.y) < r]
        self._pads = [p for p in self.all_pads if p[3].GetLeft() - r < c.x < p[3].GetRight() + r and p[3].GetTop() - r < c.y < p[3].GetBottom() + r]

    def via_ok(self, v, x, y, segs):
        """v at (x,y) with dragged segments segs=[(track, fixed_point)]"""
        net = v.GetNetCode()
        tracks, vias, pads = self._tracks, self._vias, self._pads
        hr, vr = v.GetDrill() / 2, v.GetWidth() / 2
        HOLE_V = hr + mm(0.2 + M)            # this via's hole -> other copper
        COPPER_V = vr + mm(0.1 + M)
        pt = pcbnew.VECTOR2I(int(x), int(y))
        for t in tracks:
            if t.GetNetCode() == net:
                continue
            a, b = t.GetStart(), t.GetEnd()
            if pt_seg(x, y, a.x, a.y, b.x, b.y) < max(HOLE_V, COPPER_V) + t.GetWidth() / 2:
                return False
        for o in vias:
            if o is v or o.GetNetCode() == net:
                continue
            q = o.GetPosition()
            need = max(hr + mm(0.2 + M) + o.GetWidth() / 2, o.GetDrill() / 2 + mm(0.2 + M) + vr, vr + o.GetWidth() / 2 + mm(0.1 + M))
            if math.hypot(x - q.x, y - q.y) < need:
                return False
        for pn, L, s, bb, extra in pads:
            if pn == net:
                continue
            if not (bb.GetLeft() - mm(1) < x < bb.GetRight() + mm(1) and bb.GetTop() - mm(1) < y < bb.GetBottom() + mm(1)):
                continue
            if s.Collide(pt, int(max(HOLE_V, COPPER_V + extra))):
                return False
        for t, q in segs:
            L, hw = t.GetLayer(), t.GetWidth() / 2
            A, B = (q.x, q.y), (x, y)
            seg = pcbnew.SHAPE_SEGMENT(q, pt, t.GetWidth())
            for o in tracks:
                if o is t or o.GetLayer() != L or o.GetNetCode() == net:
                    continue
                c, d = o.GetStart(), o.GetEnd()
                if seg_seg(A, B, (c.x, c.y), (d.x, d.y)) < CLR + hw + o.GetWidth() / 2:
                    return False
            for o in vias:
                if o.GetNetCode() == net:
                    continue
                c = o.GetPosition()
                if pt_seg(c.x, c.y, *A, *B) < o.GetDrill() / 2 + mm(0.2 + M) + hw:
                    return False
            for pn, PL, s, bb, extra in pads:
                if pn == net or PL != L:
                    continue
                if bb.GetRight() + mm(1) < min(A[0], B[0]) or bb.GetLeft() - mm(1) > max(A[0], B[0]) or \
                   bb.GetBottom() + mm(1) < min(A[1], B[1]) or bb.GetTop() - mm(1) > max(A[1], B[1]):
                    continue
                if s.Collide(seg, CLR + extra):
                    return False
        return True

    def attached(self, v):
        c = v.GetPosition()
        out = []
        for t in self.tracks:
            if t.GetNetCode() != v.GetNetCode():
                continue
            if t.GetStart() == c:
                out.append((t, t.GetEnd(), "s"))
            elif t.GetEnd() == c:
                out.append((t, t.GetStart(), "e"))
        return out


def main(src, dst):
    board = pcbnew.LoadBoard(src)
    B = Board(board)
    def is_bad(v):
        B.localize(v)
        return not B.via_ok(v, v.GetPosition().x, v.GetPosition().y, [])
    bad = [v for v in B.vias if is_bad(v)]
    print("violating vias:", len(bad))
    # GND: drop the router's fan-out via + its stubs; pours and finish.py's legal pad vias replace them
    gnd = board.FindNet("GND").GetNetCode()
    gbad = [v for v in bad if v.GetNetCode() == gnd]
    bad = [v for v in bad if v.GetNetCode() != gnd]
    for v in gbad:
        for t, q, _ in B.attached(v):
            B.all_tracks.remove(t); board.Delete(t)
        B.all_vias.remove(v); board.Delete(v)
    print("dropped GND vias; signal vias to move:", len(bad))
    fixed = 0
    trapped = []
    for v in bad:
        B.localize(v)
        c = v.GetPosition()
        att = B.attached(v)
        best = None
        step = mm(0.01)
        for mode in ("stub", "drag"):
            segs = [(t, c if mode == "stub" else q) for t, q, _ in att]
            for r in range(1, 61):                 # up to 0.6 mm
                n = max(8, int(2 * math.pi * r / 1.5))
                for k in range(n):
                    a = 2 * math.pi * k / n
                    x, y = c.x + r * step * math.cos(a), c.y + r * step * math.sin(a)
                    if B.via_ok(v, x, y, segs):
                        best = (int(x), int(y)); break
                if best:
                    break
            if best:
                break
        if not best:
            print("  could not fix via", v.GetNetname(), pcbnew.ToMM(c.x) - CX, pcbnew.ToMM(c.y) - CY)
            trapped.append(v.GetNetname())
            continue
        new = pcbnew.VECTOR2I(*best)
        for t, q, end in att:
            if mode == "drag":
                (t.SetStart if end == "s" else t.SetEnd)(new)
            else:
                s_ = pcbnew.PCB_TRACK(board)
                s_.SetStart(c); s_.SetEnd(new); s_.SetWidth(t.GetWidth()); s_.SetLayer(t.GetLayer()); s_.SetNet(t.GetNet())
                board.Add(s_); B.all_tracks.append(s_)
        v.SetPosition(new)
        fixed += 1
    print("fixed", fixed)
    open(os.path.join(ROOT, "work", "trapped.txt"), "w").write("\n".join(sorted(set(trapped))))
    pcbnew.SaveBoard(dst, board)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
