# Placement plan (relative to board centre) + courtyard/keep-in checker. Pure python, read-only.
import json, math, sys
W = '/benchmark/runs/claudemax-mcp-1/work/'
fps = json.load(open(W + 'fps.json'))
OX, OY = 100.0, 100.0          # board centre in absolute coords
KX, KY = 15.0, 14.0            # castellation keep-in (0.5 mm inside pad inner edge)

P = {  # ref: (rx, ry, rot)
 'J20': (0, 0, 0),
 'U3': (-1.56, -3.35, 0),
 'J1': (-13.105, -10.45, 90),
}
if len(sys.argv) > 1:
    P.update(json.load(open(sys.argv[1])))

def rot(x, y, a):
    a = math.radians(a)
    return (x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a))

def court(ref):
    rx, ry, a = P[ref]
    c = fps[ref]['court']
    pts = [rot(x, y, a) for x in (c[0], c[2]) for y in (c[1], c[3])]
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return (rx + min(xs), ry + min(ys), rx + max(xs), ry + max(ys))

def pad(ref, n):
    rx, ry, a = P[ref]
    for p in fps[ref]['pads']:
        if p['n'] == str(n) and ('F.Cu' in p['layers']):
            x, y = rot(p['x'], p['y'], a)
            return (round(rx + x, 3), round(ry + y, 3))

def check():
    bad = []
    refs = [r for r in P if r != 'J20']
    for r in refs:
        x0, y0, x1, y1 = court(r)
        if x0 < -KX - 1e-6 or x1 > KX + 1e-6 or y0 < -KY - 1e-6 or y1 > KY + 1e-6:
            bad.append(f'KEEPIN {r} {x0:.2f},{y0:.2f},{x1:.2f},{y1:.2f}')
    for i, a in enumerate(refs):
        A = court(a)
        for b in refs[i + 1:]:
            B = court(b)
            ox = min(A[2], B[2]) - max(A[0], B[0]); oy = min(A[3], B[3]) - max(A[1], B[1])
            if ox > 1e-6 and oy > 1e-6:
                bad.append(f'OVERLAP {a} {b} {ox:.2f}x{oy:.2f}')
    missing = [r for r in fps if r not in P]
    return bad, missing

if __name__ == '__main__':
    bad, missing = check()
    print('\n'.join(bad) or 'no overlaps / keep-in ok')
    print('unplaced:', ' '.join(sorted(missing)))
