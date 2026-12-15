import pcbnew, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

MX, MY = -1.42, -3.3      # modem centre
X5, Y5 = 11.32, 9.07      # nRF54L15 centre
X10, Y10 = 12.45, -7.2    # GNSS centre
XR = 11.12                # BLE RF chain x (= U5 RF pin)
# groups: (name, [(ref, x, y, rot), ...]) relative to board centre, y down
G = [
 ("carrier pads", [("J20", 0, 0, 0)]),
 ("modem", [("U3", MX, MY, 0)]),
 ("LTE antenna", [("J1", -13.0, -10.4, 90)]),
 ("modem VIN bank", [("C2", -13.805, -2.1, 90), ("C3", -13.805, 2.6, 270), ("C7", -11.08, -1.6, 90), ("C6", -11.08, 0.5, 270),
                     ("C5", -12.1, -1.6, 90), ("C4", -12.1, 0.5, 270), ("C1", -11.3, 2.6, 270)]),
 ("modem debug", [("R74", -11.6, -5.5, 0), ("R75", -11.6, -4.4, 0)]),
 ("buck", [("C8", -12.55, 5.70, 0), ("U1", -12.85, 7.69, 270), ("L1", -12.85, 11.09, 270), ("C9", -9.95, 12.1, 90)]),
 ("host MCU", [("U5", X5, Y5, 90)]),
 ("host DCDC/decoupling", [("C32", 6.9, 5.95, 180), ("C31", 5.39, 5.95, 180), ("L3", 6.25, 7.1, 180), ("FB2", 7.25, 8.55, 270),
                           ("C35", 4.45, 7.4, 90), ("C37", 6.25, 9.4, 270), ("C39", 5.45, 9.4, 270), ("C36", 4.65, 9.4, 270),
                           ("C34", 12.4, 13.6, 180), ("C33", 14.2, 13.6, 0)]),
 ("host crystals", [("Y1", 9.23, 3.9, 0), ("Y2", 5.54, 12.7, 180)]),
 ("BLE RF chain", [("L4", XR, 4.645, 90), ("L5", XR, 3.145, 90), ("L6", XR, 1.645, 90),
                   ("C40", XR + 1.16, 3.895, 0), ("C41", XR + 1.16, 2.395, 0), ("C42", XR + 1.16, 1.02, 0), ("J2", XR, -1.735, 0)]),
 ("host reset", [("C44", 13.45, 4.3, 90), ("R33", 13.45, 2.8, 270), ("C45", 14.4, 2.8, 90), ("R34", 13.95, 0.95, 270)]),
 ("I2C pull-ups", [("R90", 6.4, 10.775, 0), ("R91", 4.42, 10.775, 0)]),
 ("flash", [("U8", -1.25, 8.8, 0), ("C43", 2.85, 6.3, 90), ("C30", 3.25, 8.5, 270), ("R32", 2.92, 10.95, 90),
            ("R30", -5.65, 6.9, 0), ("R31", -5.88, 9.435, 0)]),
 ("GNSS", [("U10", X10, Y10, 90), ("J10", X10 - 1.5, -12.1, 0), ("C81", X10 - 1.98, -4.145, 180), ("C80", X10 - 0.06, -4.145, 0),
           ("R81", 14.2, -10.74, 90), ("R80", 14.2, -12.7, 90)]),
 ("modem-host series R", [("R69", 8.275, -2.98, 90), ("R68", 8.275, -1.48, 90), ("R73", 8.275, 0.02, 90),
                          ("R71", 8.65, -7.7, 180), ("R70", 8.65, -9.3, 180), ("R72", 8.65, -6.1, 180)]),
 ("modem power-key/reset FETs", [("Q1", -8.25, 6.45, 0), ("R67", -6.92, 6.45, 270), ("R66", -8.25, 8.33, 270)]),
 ("SIM1", [("R23", -7.5, 11.52, 270), ("R22", -6.46, 11.52, 270), ("R21", -5.42, 11.52, 270), ("R27", -8.6, 11.52, 270),
           ("C25", -8.015, 13.25, 90), ("C24", -6.745, 13.25, 90), ("C23", -5.475, 13.25, 90), ("C26", -4.205, 13.25, 90)]),
 ("SIM2", [("R24", -0.28, -12.52, 180), ("R25", -2.24, -12.52, 180), ("R26", -4.2, -12.52, 180),
           ("C27", -1.2, -13.605, 0), ("C28", -3.0, -13.605, 0), ("C29", -4.5, -13.605, 0)]),
 ("modem IO decoupling", [("C22", 4.6, -13.0, 90)]),
]

def crt(fp):
    c = fp.GetCourtyard(pcbnew.F_CrtYd)
    if not c.OutlineCount(): return None
    bb = c.BBox()
    return (pcbnew.ToMM(bb.GetLeft()) - CX, pcbnew.ToMM(bb.GetTop()) - CY, pcbnew.ToMM(bb.GetRight()) - CX, pcbnew.ToMM(bb.GetBottom()) - CY)

def check(b, refs):
    bad = 0
    boxes = {r: crt(b.FindFootprintByReference(r)) for r in refs}
    boxes = {r: c for r, c in boxes.items() if c}
    rs = sorted(boxes)
    for r in rs:
        l, t, rr, bt = boxes[r]
        if l < -15.0001 or rr > 15.0001 or t < -14.0001 or bt > 14.0001:
            print("KEEPIN", r, [round(v, 3) for v in boxes[r]]); bad += 1
    for i, r in enumerate(rs):
        for q in rs[i + 1:]:
            a, c = boxes[r], boxes[q]
            ox = min(a[2], c[2]) - max(a[0], c[0]); oy = min(a[3], c[3]) - max(a[1], c[1])
            if ox > 1e-4 and oy > 1e-4:
                print("OVERLAP", r, q, round(ox, 3), round(oy, 3)); bad += 1
    return bad

if __name__ == "__main__":
    dry = "--dry" in sys.argv
    b = load()
    assert len(b.GetFootprints()) == 78
    seen = set()
    # outline first
    r = pcbnew.PCB_SHAPE(b); r.SetShape(pcbnew.SHAPE_T_RECT); r.SetStart(P(-16.5, -15.5)); r.SetEnd(P(16.5, 15.5))
    r.SetLayer(pcbnew.Edge_Cuts); r.SetWidth(mm(0.1)); b.Add(r)
    if not dry: snap(b, "place", "board outline 33x31 on Edge.Cuts", placed=0)
    n = 0
    for name, items in G:
        for ref, x, y, rot in items:
            fp = b.FindFootprintByReference(ref)
            assert ref not in seen, ref
            seen.add(ref)
            fp.SetPosition(P(x, y)); fp.SetOrientationDegrees(rot)
            assert fp.GetLayer() == pcbnew.F_Cu or ref == "J20"
            n += 1
            if not dry: snap(b, "place", f"{name}: {ref}", placed=n)
    assert len(seen) == 78, len(seen)
    # rotation sanity: J1 pad1 right of centre; U5 RF pin (31) on top side at x5-0.2; L4 pad 1 below pad 2
    assert pad(b, "J1", 1)[0] > -13.0 + 1.4, pad(b, "J1", 1)
    p = pad(b, "U5", 31); assert abs(p[0] - (X5 - 0.2)) < 0.01 and p[1] < Y5 - 2.5, p
    assert pad(b, "L4", 1)[1] > pad(b, "L4", 2)[1]
    bad = check(b, seen)
    print("placed", n, "problems", bad)
    if not dry: save(b)
