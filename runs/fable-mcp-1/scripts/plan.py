# Read-only placement planner: checks courtyard overlaps / keep-in for a planned
# placement (relative to board centre 100,100) and writes scripts/place.json.
# usage: plan.py board.kicad_pcb [REF ...]   (REFs: print planned pad positions)
import sys, json, pcbnew
mm = pcbnew.ToMM
b = pcbnew.LoadBoard(sys.argv[1])
CX, CY = 100.0, 100.0
KEEP = (-15.0, -14.0, 15.0, 14.0)

# ref: (u, v, rot)   pad-1 direction for 2-pin parts: L=0, D=90, R=180, U=270
P = {
 "J20": (0, 0, 0), "U3": (-4.65, -1.0, 0), "J1": (-11.25, -12.08, 0),
 # left column: debug series R + VIN decoupling
 "R74": (-14.40, -6.39, 270), "R75": (-14.40, -4.89, 270),
 "C1": (-14.40, -3.14, 90), "C6": (-14.40, -1.19, 270), "C7": (-14.40, 0.72, 90),
 "C5": (-14.40, 2.78, 270), "C4": (-14.40, 4.70, 270),
 # top strip: SIM2, modem IO cap, series R
 "R26": (-4.445, -11.47, 90), "R25": (-3.175, -11.47, 90), "R24": (-1.905, -11.47, 90),
 "C29": (-3.81, -13.20, 270), "C28": (-2.54, -13.20, 270), "C27": (-1.27, -13.20, 270),
 "C22": (0.85, -10.71, 90), "R72": (-0.25, -10.46, 270), "R70": (1.95, -10.46, 270),
 # host MCU + BLE chain
 "U5": (10.2, -1.5, 90),
 "L4": (10.0, -5.93, 90), "L5": (10.0, -7.42, 90), "L6": (10.0, -8.91, 90),
 "J2": (10.0, -12.08, 0),
 "C40": (11.16, -6.675, 0), "C41": (11.16, -8.165, 0), "C42": (11.16, -9.30, 0),
 "Y1": (7.25, -7.95, 0), "C37": (9.18, -5.93, 90), "C33": (6.9, -5.59, 180),
 # left gap column U3<->U5
 "R71": (5.25, -5.40, 180), "C34": (5.35, -4.52, 180), "L3": (5.35, -2.70, 270),
 "C35": (5.35, -0.88, 180), "FB2": (5.35, -0.06, 180), "C36": (5.35, 0.76, 0),
 "C39": (5.35, 1.58, 0), "R69": (5.35, 2.40, 180), "R68": (5.35, 3.22, 180),
 "R73": (5.35, 4.04, 180), "C26": (5.35, 4.86, 0),
 "Y2": (8.47, 3.5, 0), "C31": (11.6, 2.93, 270), "C30": (13.5, 2.93, 0),
 "C32": (14.45, 0.22, 270),
 # reset RC
 "R34": (13.9, -9.1, 0), "C45": (14.2, -8.1, 180), "R33": (14.2, -7.2, 180), "C44": (14.2, -6.3, 0),
 # flash + pull-ups
 "U8": (11.60, 10.35, 90), "C43": (9.695, 5.94, 90), "R30": (8.75, 5.94, 270),
 "R32": (11.10, 5.70, 270), "R31": (12.25, 5.70, 270), "R91": (13.39, 5.70, 270), "R90": (14.45, 5.70, 270),
 # bottom band: bulk, buck, SIM1, GNSS
 "C2": (-12.64, 8.91, 0), "C3": (-12.64, 11.32, 0), "R27": (-12.0, 13.26, 0),
 "U1": (-8.83, 9.87, 0), "C8": (-8.83, 11.62, 180), "R66": (-8.83, 8.33, 0),
 "Q1": (-8.83, 13.19, 90), "L1": (-5.22, 9.87, 0), "C9": (-4.53, 12.78, 180),
 "R67": (-6.68, 13.02, 90),
 "R21": (-2.54, 8.69, 270), "R22": (-2.54, 10.65, 270), "R23": (-2.54, 12.61, 270),
 "C23": (-1.61, 8.47, 90), "C24": (-1.61, 9.97, 90), "C25": (-1.61, 11.47, 90),
 "U10": (1.34, 11.45, 0), "C81": (-0.24, 8.31, 0), "C80": (1.68, 8.31, 0),
 "J10": (6.24, 10.0, 270), "R81": (4.9, 13.16, 0), "R80": (6.86, 13.16, 0),
}
GROUPS = [
 ["J20"], ["U3"], ["J1"], ["R74", "R75"], ["C1", "C6", "C7", "C5", "C4"],
 ["R26", "R25", "R24"], ["C29", "C28", "C27"], ["C22", "R72", "R70"],
 ["U5"], ["L4", "L5", "L6"], ["C40", "C41", "C42"], ["J2"], ["Y1", "C37", "C33"],
 ["R71", "C34", "L3"], ["C35", "FB2", "C36", "C39"], ["R69", "R68", "R73", "C26"],
 ["Y2", "C31", "C30", "C32"], ["R34", "C45", "R33", "C44"],
 ["U8", "C43", "R30"], ["R32", "R31", "R91", "R90"],
 ["C2", "C3", "R27"], ["U1", "C8", "L1", "C9"], ["Q1", "R66", "R67"],
 ["R21", "R22", "R23"], ["C23", "C24", "C25"], ["U10", "C81", "C80"], ["J10", "R81", "R80"],
]

def rot(x, y, r):
    return {0: (x, y), 90: (y, -x), 180: (-x, -y), 270: (-y, x)}[r % 360]

def rect(fp, u, v, r):
    cy = fp.GetCourtyard(pcbnew.F_CrtYd)
    if not cy.OutlineCount():
        return None
    bb = cy.BBox(); p = fp.GetPosition()
    xs, ys = [], []
    for x, y in ((bb.GetLeft(), bb.GetTop()), (bb.GetRight(), bb.GetBottom())):
        rx, ry = rot(mm(x - p.x), mm(y - p.y), r)
        xs.append(u + rx); ys.append(v + ry)
    return (min(xs), min(ys), max(xs), max(ys))

fps = {f.GetReference(): f for f in b.GetFootprints()}
for f in fps.values():
    assert f.GetOrientationDegrees() == 0, f.GetReference()
missing = sorted(set(fps) - set(P)); extra = sorted(set(P) - set(fps))
print("unplanned:", missing, "unknown:", extra)
ingroups = [r for g in GROUPS for r in g]
assert sorted(ingroups) == sorted(P), set(P) ^ set(ingroups)
R = {r: rect(fps[r], *P[r]) for r in P if r in fps}
bad = 0
refs = [r for r in R if R[r]]
for i, a in enumerate(refs):
    A = R[a]
    if a != "J20" and (A[0] < KEEP[0] - 1e-6 or A[1] < KEEP[1] - 1e-6 or A[2] > KEEP[2] + 1e-6 or A[3] > KEEP[3] + 1e-6):
        print("KEEPIN", a, [round(t, 3) for t in A]); bad += 1
    for c in refs[i + 1:]:
        B = R[c]
        ox = min(A[2], B[2]) - max(A[0], B[0]); oy = min(A[3], B[3]) - max(A[1], B[1])
        if ox > 1e-6 and oy > 1e-6:
            print("OVERLAP", a, c, round(ox, 3), round(oy, 3)); bad += 1
print("violations:", bad)
for r in sys.argv[2:]:
    f = fps[r]; u, v, ro = P[r]; p0 = f.GetPosition()
    for pad in f.Pads():
        if not pad.GetNumber() or not pad.GetLayerSet().Contains(pcbnew.F_Cu) and not pad.GetLayerSet().Contains(pcbnew.B_Cu):
            continue
        q = pad.GetPosition(); rx, ry = rot(mm(q.x - p0.x), mm(q.y - p0.y), ro)
        print(f"{r}.{pad.GetNumber()} ({u+rx:.3f},{v+ry:.3f}) abs=({CX+u+rx:.3f},{CY+v+ry:.3f}) {pad.GetNetname()}")
json.dump([{r: {"x": round(CX + P[r][0], 4), "y": round(CY + P[r][1], 4), "rot": P[r][2]} for r in g} for g in GROUPS],
          open(__file__.rsplit("/", 1)[0] + "/place.json", "w"))
