# Read-only: checks a proposed placement (board-local mm, J20 at 0,0) for courtyard overlap + keep-in.
import pcbnew, sys, json, math
b = pcbnew.LoadBoard("hardware/c1/c1.kicad_pcb")
P = json.load(open("scripts/placement.json"))
OX, OY = 100.0, 100.0
KX, KY = 15.0, 14.0
def local_cy(fp):
    o = fp.GetPosition(); r = fp.GetOrientationDegrees()
    poly = fp.GetCourtyard(pcbnew.F_CrtYd)
    pts = []
    for i in range(poly.OutlineCount()):
        ol = poly.Outline(i)
        for j in range(ol.PointCount()):
            p = ol.CPoint(j); pts.append((pcbnew.ToMM(p.x-o.x), pcbnew.ToMM(p.y-o.y)))
    return pts
boxes = {}
for fp in b.GetFootprints():
    ref = fp.GetReference()
    if ref == "J20": continue
    if ref not in P: print("MISSING", ref); continue
    x, y, rot = P[ref]
    t = math.radians(rot)
    pts = [(x + px*math.cos(t) + py*math.sin(t), y - px*math.sin(t) + py*math.cos(t)) for px, py in local_cy(fp)]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    boxes[ref] = (min(xs), min(ys), max(xs), max(ys))
bad = 0
for r, (x0, y0, x1, y1) in boxes.items():
    if x0 < -KX-1e-6 or x1 > KX+1e-6 or y0 < -KY-1e-6 or y1 > KY+1e-6:
        print(f"KEEPIN {r} {x0:.2f},{y0:.2f},{x1:.2f},{y1:.2f}"); bad += 1
refs = sorted(boxes)
for i, a in enumerate(refs):
    for c in refs[i+1:]:
        A, B = boxes[a], boxes[c]
        ox = min(A[2], B[2]) - max(A[0], B[0]); oy = min(A[3], B[3]) - max(A[1], B[1])
        if ox > 1e-3 and oy > 1e-3:
            print(f"OVERLAP {a} {c} {ox:.2f}x{oy:.2f}"); bad += 1
print("bad", bad, "placed", len(boxes))
if "--moves" in sys.argv:
    print(json.dumps({r: {"x": round(v[0]+OX, 3), "y": round(v[1]+OY, 3), "rotation": v[2], "unit": "mm"} for r, v in P.items()}))
