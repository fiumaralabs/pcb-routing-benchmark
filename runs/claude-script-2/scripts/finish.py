"""Pour GND on every layer, stitch with vias (RF fences + grid), refill. finish.py in.kicad_pcb out.kicad_pcb"""
import math, sys
import pcbnew
from common import *
from preroute import zone, BOARD

CU = [pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.In3_Cu, pcbnew.In4_Cu, pcbnew.B_Cu]
VIA_D, VIA_DRILL = 0.3, 0.15


def fill(board):
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())


class Obstacles:
    def __init__(self, board, gnd):
        self.items = []   # (layer or None for all, shape, is_hole)
        for fp in board.GetFootprints():
            for p in fp.Pads():
                for L in CU:
                    if p.IsOnLayer(L) and p.GetNetCode() != gnd:
                        self.items.append((L, p.GetEffectiveShape(L), 0.2 if p.GetNetClassName().startswith('RF50') else 0.14))
                if p.HasHole():
                    self.items.append((None, p.GetEffectiveHoleShape(), 0.2 + 0.1))
                elif p.GetNetCode() == gnd and min(p.GetSize(pcbnew.F_Cu).x, p.GetSize(pcbnew.F_Cu).y) < mm(2):
                    # no via-in-pad on small GND pads; exposed pads get a thermal array below
                    self.items.append((p.GetLayer(), p.GetEffectiveShape(p.GetLayer()), 0.05))
            for z in fp.Zones():          # connector keepouts
                if z.GetIsRuleArea() and z.GetDoNotAllowVias():
                    self.items.append((None, z.Outline(), 0.0))
        for t in board.GetTracks():
            if t.GetClass() == "PCB_VIA":
                self.items.append((None, t.GetEffectiveShape(pcbnew.F_Cu), 0.25 if t.GetNetCode() == gnd else 0.3))
            elif t.GetNetCode() != gnd:
                self.items.append((t.GetLayer(), t.GetEffectiveShape(t.GetLayer()), 0.2 if t.GetNetClassName().startswith("RF50") else 0.14))
        self.added = []

    def ok(self, pt):
        r = mm(VIA_D / 2)
        for L, shape, clr in self.items:
            if shape.Collide(pt, r + mm(clr)):
                return False
        for q in self.added:
            if (q - pt).EuclideanNorm() < mm(0.7):
                return False
        return True


def add_via(board, gnd, pt, obs):
    v = pcbnew.PCB_VIA(board)
    v.SetPosition(pt); v.SetWidth(mm(VIA_D)); v.SetDrill(mm(VIA_DRILL))
    v.SetViaType(pcbnew.VIATYPE_THROUGH); v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
    v.SetNetCode(gnd)
    board.Add(v)
    obs.added.append(pt)


def cleanup(board):
    """Router artefacts: necked tracks, oversize vias, track ends on the board edge, half-pad thermals, silk refs."""
    j20 = board.FindFootprintByReference("J20")
    edge_pads = [p for p in j20.Pads() if p.HasHole()]
    for p in edge_pads:
        p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    for t in board.GetTracks():
        if t.GetClass() == "PCB_VIA":
            if t.GetDrill() == mm(0.15):
                t.SetWidth(mm(0.3))
            continue
        if t.GetWidth() < mm(0.1):
            t.SetWidth(mm(0.1))
        for get, set_ in ((t.GetStart, t.SetStart), (t.GetEnd, t.SetEnd)):
            e = get()
            for p in edge_pads:
                c = p.GetPosition()
                if p.GetBoundingBox().Contains(e):
                    x, y = pcbnew.ToMM(e.x) - CX, pcbnew.ToMM(e.y) - CY
                    if abs(x) > W / 2 - .7:
                        x = math.copysign(W / 2 - .7, x)
                    if abs(y) > H / 2 - .7:
                        y = math.copysign(H / 2 - .7, y)
                    set_(P(x, y))
    for fp in board.GetFootprints():
        fp.Reference().SetLayer(pcbnew.F_Fab)


def in_board(x, y, m=0.55):
    return abs(x) <= W / 2 - m and abs(y) <= H / 2 - m


def main(src, dst):
    board = pcbnew.LoadBoard(src)
    gnd = board.FindNet("GND").GetNetCode()
    net = board.FindNet("GND")
    for z in list(board.Zones()):
        board.Delete(z)
    cleanup(board)
    zone(board, net, pcbnew.F_Cu, BOARD, name="GND_F")
    for L in CU[1:]:
        zone(board, net, L, BOARD, name="GND_" + board.GetLayerName(L))
    # VIN plane on In3 under the supply bank: edge pads 6/7 -> C2/C3/C4-C8 -> U3 VIN pins
    zone(board, board.FindNet("VIN"), pcbnew.In3_Cu,
         [(-16.5, -4.6), (-10.6, -4.6), (-10.6, 11.9), (-16.5, 11.9)], prio=1, name="VIN_In3")
    obs = Obstacles(board, gnd)
    n0 = len(obs.added)
    # 1) fences along RF50 tracks, both sides, every 0.6 mm
    for t in board.GetTracks():
        if t.GetClass() != "PCB_TRACK" or not t.GetNetClassName().startswith("RF50"):
            continue
        a, b = t.GetStart(), t.GetEnd()
        L = (b - a).EuclideanNorm()
        if L == 0:
            continue
        ux, uy = (b.x - a.x) / L, (b.y - a.y) / L
        steps = max(1, int(pcbnew.ToMM(L) / 0.6))
        for i in range(steps + 1):
            cx, cy = a.x + (b.x - a.x) * i / steps, a.y + (b.y - a.y) * i / steps
            for side in (-1, 1):
                for off in (0.55, 0.7, 0.85):
                    pt = pcbnew.VECTOR2I(int(cx - uy * side * mm(off)), int(cy + ux * side * mm(off)))
                    if in_board(pcbnew.ToMM(pt.x) - CX, pcbnew.ToMM(pt.y) - CY) and obs.ok(pt):
                        add_via(board, gnd, pt, obs)
                        break
    rf = len(obs.added) - n0
    # 1b) thermal/ground via arrays in exposed pads (U5, U8)
    ep = 0
    for fp in board.GetFootprints():
        for p in fp.Pads():
            sz = p.GetSize(pcbnew.F_Cu)
            if p.GetNetCode() != gnd or p.HasHole() or min(sz.x, sz.y) < mm(2):
                continue
            bb = p.GetBoundingBox()
            x0, y0, x1, y1 = (pcbnew.ToMM(v) for v in (bb.GetLeft(), bb.GetTop(), bb.GetRight(), bb.GetBottom()))
            nx, ny = max(2, int((x1 - x0 - 0.8) / 1.0) + 1), max(2, int((y1 - y0 - 0.8) / 1.0) + 1)
            for i in range(nx):
                for j in range(ny):
                    x = x0 + 0.4 + (x1 - x0 - 0.8) * i / (nx - 1)
                    y = y0 + 0.4 + (y1 - y0 - 0.8) * j / (ny - 1)
                    pt = pcbnew.VECTOR2I(mm(x), mm(y))
                    if p.GetEffectiveShape(pcbnew.F_Cu).Collide(pt, 0) and obs.ok(pt):
                        add_via(board, gnd, pt, obs); ep += 1
    print("exposed-pad vias", ep)
    # 2) every GND SMD pad gets a via within 0.9 mm if it has none
    pads = 0
    for fp in board.GetFootprints():
        for p in fp.Pads():
            if p.GetNetCode() != gnd or p.HasHole() or not p.IsOnLayer(pcbnew.F_Cu):
                continue
            c = p.GetPosition()
            have = any(t.GetClass() == "PCB_VIA" and t.GetNetCode() == gnd and (t.GetPosition() - c).EuclideanNorm() < mm(0.9)
                       for t in board.GetTracks())
            if have or any((q - c).EuclideanNorm() < mm(0.9) for q in obs.added):
                continue
            done = False
            for rr in (0.45, 0.55, 0.65, 0.8):
                for k in range(16):
                    a = 2 * math.pi * k / 16
                    pt = pcbnew.VECTOR2I(int(c.x + mm(rr) * math.cos(a)), int(c.y + mm(rr) * math.sin(a)))
                    if in_board(pcbnew.ToMM(pt.x) - CX, pcbnew.ToMM(pt.y) - CY) and obs.ok(pt):
                        add_via(board, gnd, pt, obs); pads += 1; done = True
                        break
                if done:
                    break
    # 3) perimeter + grid stitching
    grid = 0
    step = 1.0
    ys = [i * step for i in range(-15, 16)]
    for y in ys:
        for x in [i * step for i in range(-16, 17)]:
            perim = abs(x) > W / 2 - 2.2 or abs(y) > H / 2 - 2.2
            if not perim and (round(x) + round(y)) % 2:
                continue        # sparser grid inside
            if not in_board(x, y, 0.6):
                continue
            pt = P(x, y)
            if obs.ok(pt):
                add_via(board, gnd, pt, obs); grid += 1
    print(f"stitching vias: rf={rf} pads={pads} grid={grid}")
    fill(board)
    pcbnew.SaveBoard(dst, board)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
