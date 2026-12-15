"""Place all 78 footprints, draw the outline, check courtyards/keep-in. --frames to record."""
import os, sys, shutil
import pcbnew
from common import *

SRC = os.path.join(ROOT, "hardware/c1/c1.kicad_pcb")

# board-relative (x, y, rot) per group; order = placement/recording order
GROUPS = [
    ("modem", {"U3": (-3.2, 4.0, 0)}),
    ("host", {"U5": (10.54, -1.0, 90)}),
    ("rf connectors", {"J1": (-9.8, -7.1, 0), "J2": (14.0, -11.6, 270), "J10": (-2.0, -7.5, 90)}),
    ("VIN bank", {"C3": (-13.75, -2.3, 90), "C2": (-13.75, 2.4, 90), "C6": (-13.7, 5.3, 180),
                  "C7": (-13.7, 6.35, 180), "C5": (-13.7, 7.4, 180), "C4": (-13.7, 8.45, 180),
                  "C8": (-13.75, 10.4, 90)}),
    ("1V8 buck", {"L1": (-13.0, -12.3, 180), "U1": (-9.0, -13.0, 180), "C9": (-9.3, -9.85, 0),
                  "C1": (-9.0, -11.35, 0)}),
    ("host decoupling", {"C31": (6.44, -3.5, 90), "C35": (6.44, -2.0, 90), "C36": (9.4, -6.95, 90),
                         "C37": (9.5, -5.45, 90), "C39": (9.4, -8.45, 90), "L3": (7.5, -8.4, 0),
                         "FB2": (7.5, -9.9, 0), "C34": (12.4, 3.3, 0), "C33": (14.0, 3.3, 0),
                         "C30": (-5.7, -9.2, 0), "C32": (14.605, 0.4, 90), "C43": (8.05, 13.3, 0),
                         "C80": (-5.7, -7.6, 0), "C81": (-5.7, -6.5, 0)}),
    ("crystals", {"Y1": (7.5, -6.3, 0), "Y2": (8.5, 4.05, 0)}),
    ("BLE match", {"L4": (10.34, -5.42, 90), "L5": (10.34, -6.97, 90), "L6": (10.34, -8.52, 90),
                   "C40": (11.49, -5.74, 0), "C41": (11.49, -7.29, 0), "C42": (11.49, -8.84, 0)}),
    ("reset", {"R33": (13.05, -5.1, 0), "C44": (13.05, -5.9, 0), "R34": (13.6, -6.85, 0),
               "C45": (13.05, -7.8, 0), "R67": (13.8, -8.75, 0)}),
    ("flash", {"U8": (11.35, 9.2, 0), "R30": (9.55, 13.3, 0), "R31": (11.3, 13.3, 0),
               "R32": (13.3, 13.3, 0)}),
    ("GNSS", {"U10": (3.2, -9.0, 180), "R80": (3.2, -12.1, 0), "R81": (3.2, -13.2, 0), "C22": (2.3, -5.6, 0)}),
    ("SIM2", {"R26": (-6.99, -11.4, 90), "R25": (-5.72, -11.4, 90), "R24": (-4.45, -11.4, 90),
              "C29": (-6.99, -13.2, 90), "C28": (-5.72, -13.2, 90), "C27": (-4.45, -13.2, 90)}),
    ("SIM1", {"R27": (-12.6, 13.35, 0), "C25": (-7.7, 13.35, 0), "C24": (-6.2, 13.35, 0),
              "C23": (-4.7, 13.35, 0), "C26": (-3.1, 13.35, 0), "R23": (0.3, 13.35, 0),
              "R22": (2.3, 13.35, 0), "R21": (4.3, 13.35, 0)}),
    ("modem interface", {"R68": (6.95, 5.8, 0), "R69": (6.95, 6.6, 0), "R70": (6.95, 7.4, 0),
                         "R71": (6.95, 8.2, 0), "R72": (6.95, 9.0, 0), "R73": (6.95, 9.8, 0),
                         "Q1": (6.9, 11.1, 0), "R66": (6.3, 13.3, 0),
                         "R74": (-13.9, -6.1, 0), "R75": (-13.9, -5.2, 0)}),
    ("carrier I2C", {"R90": (11.6, 4.65, 0), "R91": (13.6, 4.65, 0)}),
]


def courtyard_box(fp):
    cy = fp.GetCourtyard(pcbnew.F_CrtYd)
    bb = cy.BBox()
    return [pcbnew.ToMM(v) for v in (bb.GetLeft(), bb.GetTop(), bb.GetRight(), bb.GetBottom())]


def keepin_rects(board):
    """Pad copper inflated by 0.5 mm, board-relative."""
    j20 = board.FindFootprintByReference("J20")
    out = []
    for p in j20.Pads():
        if not p.HasHole():
            continue
        bb = p.GetBoundingBox()
        out.append((pcbnew.ToMM(bb.GetLeft()) - CX - .5, pcbnew.ToMM(bb.GetTop()) - CY - .5,
                    pcbnew.ToMM(bb.GetRight()) - CX + .5, pcbnew.ToMM(bb.GetBottom()) - CY + .5))
    return out


def inter(a, b):
    return a[0] < b[2] - 1e-6 and b[0] < a[2] - 1e-6 and a[1] < b[3] - 1e-6 and b[1] < a[3] - 1e-6


def check(board):
    keep = keepin_rects(board)
    boxes = {}
    bad = 0
    for fp in board.GetFootprints():
        r = fp.GetReference()
        if r == "J20":
            continue
        x0, y0, x1, y1 = courtyard_box(fp)
        b = (x0 - CX, y0 - CY, x1 - CX, y1 - CY)
        boxes[r] = b
        if b[0] < -W / 2 + .3 or b[2] > W / 2 - .3 or b[1] < -H / 2 + .3 or b[3] > H / 2 - .3:
            print("EDGE", r, b); bad += 1
        for k in keep:
            if inter(b, k):
                print("KEEPIN", r, [round(v, 2) for v in b]); bad += 1; break
    refs = sorted(boxes)
    for i, a in enumerate(refs):
        for b in refs[i + 1:]:
            if inter(boxes[a], boxes[b]):
                print("OVERLAP", a, b, [round(v, 3) for v in boxes[a]], [round(v, 3) for v in boxes[b]]); bad += 1
    print("violations:", bad)
    return bad


def main():
    rec = "--frames" in sys.argv
    shutil.copy(SRC, OUT)
    board = pcbnew.LoadBoard(OUT)
    j20 = board.FindFootprintByReference("J20")
    j20.SetPosition(P(0, 0))
    # outline
    rect = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_RECTANGLE)
    rect.SetStart(P(-W / 2, -H / 2)); rect.SetEnd(P(W / 2, H / 2))
    rect.SetLayer(pcbnew.Edge_Cuts); rect.SetWidth(mm(0.05))
    board.Add(rect)
    placed = 1
    if rec:
        pcbnew.SaveBoard(OUT, board)
        frame(OUT, "place", "J20 + outline", placed, 0, None)
    for name, parts in GROUPS:
        for ref, (x, y, rot) in parts.items():
            fp = board.FindFootprintByReference(ref)
            fp.SetOrientationDegrees(rot)
            fp.SetPosition(P(x, y))
            placed += 1
            if rec:
                pcbnew.SaveBoard(OUT, board)
                frame(OUT, "place", f"{name}: {ref}", placed, 0, None)
    pcbnew.SaveBoard(OUT, board)
    left = [f.GetReference() for f in board.GetFootprints() if pcbnew.ToMM(f.GetPosition().x) > 140]
    print("placed", placed, "unplaced:", left)
    check(board)


if __name__ == "__main__":
    main()
