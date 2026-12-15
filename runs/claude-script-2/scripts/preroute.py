"""Hand-route the RF50 lines, add GND planes (In1, B.Cu), export a Specctra DSN for Freerouting."""
import re, sys
import pcbnew
from common import *

RF = [  # (net-owning pad A, pad B, via points) board-relative
    (("J1", "1"), ("U3", "35"), []),
    (("J10", "1"), ("U10", "B9"), []),
    (("U5", "31"), ("L4", "1"), []),
    (("L4", "2"), ("L5", "1"), []),
    (("L5", "2"), ("L6", "1"), []),
    (("L6", "2"), ("J2", "1"), [(10.34, -10.6), (11.34, -11.6)]),
    (("L4", "2"), ("C40", "1"), []),
    (("L5", "2"), ("C41", "1"), []),
    (("L6", "2"), ("C42", "1"), []),
]


def pad(board, ref, num):
    return board.FindFootprintByReference(ref).FindPadByNumber(num)


def track(board, a, b, net, width, layer=pcbnew.F_Cu, locked=True):
    t = pcbnew.PCB_TRACK(board)
    t.SetStart(a); t.SetEnd(b); t.SetWidth(mm(width)); t.SetLayer(layer); t.SetNet(net)
    t.SetLocked(locked)
    board.Add(t)
    return t


def zone(board, net, layer, pts, clearance=0.15, prio=0, name=""):
    z = pcbnew.ZONE(board)
    z.SetLayer(layer); z.SetNet(net); z.SetAssignedPriority(prio)
    z.SetLocalClearance(mm(clearance))
    z.SetMinThickness(mm(0.1))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(mm(0.15)); z.SetThermalReliefSpokeWidth(mm(0.2))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    if name:
        z.SetZoneName(name)
    o = z.Outline(); o.NewOutline()
    for x, y in pts:
        o.Append(mm(CX + x), mm(CY + y))
    board.Add(z)
    return z


BOARD = [(-W / 2, -H / 2), (W / 2, -H / 2), (W / 2, H / 2), (-W / 2, H / 2)]


def main():
    board = pcbnew.LoadBoard(OUT)
    for t in list(board.GetTracks()):
        board.Delete(t)
    for z in list(board.Zones()):
        board.Delete(z)
    for a, b, mids in RF:
        pa, pb = pad(board, *a), pad(board, *b)
        pts = [pa.GetPosition()] + [P(x, y) for x, y in mids] + [pb.GetPosition()]
        for p, q in zip(pts, pts[1:]):
            track(board, p, q, pa.GetNet(), 0.199)
    gnd = board.FindNet("GND")
    zone(board, gnd, pcbnew.In1_Cu, BOARD, name="GND_In1")
    zone(board, gnd, pcbnew.B_Cu, BOARD, name="GND_B")
    pcbnew.SaveBoard(OUT, board)
    dsn = os.path.join(ROOT, "work", "c1.dsn")
    assert pcbnew.ExportSpecctraDSN(board, dsn)
    s = open(dsn).read()
    # GND-only planes: not available for signal routing
    for L in ("In1.Cu", "B.Cu"):
        s = s.replace(f"(layer {L}\n      (type signal)", f"(layer {L}\n      (type power)")
    # power class: 0.3 mm so it can enter 0.2 mm QFN pins legally
    s = re.sub(r"(class Power,Default.*?\(width )500", r"\g<1>300", s, flags=re.S)
    open(dsn, "w").write(s)
    print("DSN written", dsn)


if __name__ == "__main__":
    main()
