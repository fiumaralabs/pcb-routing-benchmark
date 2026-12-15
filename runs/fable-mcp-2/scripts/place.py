# placement table (board-relative mm, origin = J20 centre) -> checks + MCP move groups
import json, math, sys
OX, OY = 100.0, 100.0
d = json.load(open('logs/dump0.json'))['fps']
G = {  # group: {ref: (x, y, rot)}
 'edge':   {'J20': (0, 0, 0)},
 'modem':  {'U3': (-3.4, 4.2, 0)},
 'vin':    {'C2': (-13.775, 1.98, 90), 'C3': (-13.775, 10.52, 270), 'C4': (-14.2825, 5.29, 90), 'C5': (-13.2625, 5.29, 90),
            'C6': (-14.2825, 7.21, 270), 'C7': (-13.2625, 7.21, 270), 'C1': (-13.775, -1.0, 0)},
 'debug':  {'R74': (-13.775, -3.4, 0), 'R75': (-13.775, -2.6, 0)},
 'lte':    {'J1': (-10.0, -6.84, 0)},
 'buck':   {'C8': (-14.2, -11.3, 90), 'U1': (-12.19, -11.3, 0), 'L1': (-8.79, -11.3, 0), 'C9': (-5.89, -11.3, 90)},
 'gnss':   {'U10': (0.9, -10.205, 0), 'J10': (5.79, -11.705, 270), 'C81': (-2.61, -11.705, 180), 'C80': (-0.08, -7.145, 180),
            'R80': (1.45, -6.68, 270), 'R81': (2.9, -6.68, 270)},
 'sim2':   {'R24': (-2.2, -5.5, 90), 'R25': (-3.4, -5.5, 90), 'R26': (-4.6, -5.5, 90),
            'C27': (-2.2, -7.23, 90), 'C28': (-3.4, -7.23, 90), 'C29': (-4.6, -7.23, 90), 'C22': (2.57, -5.1, 0)},
 'host':   {'U5': (10.5, -1.3, 90)},
 'hostpwr':{'L3': (5.2, -5.2, 180), 'C35': (4.5, -6.65, 90), 'FB2': (5.3, -6.65, 90), 'C36': (5.3, -8.15, 90), 'C37': (6.29, -2.1, 90),
            'C31': (7.3, -5.725, 90), 'C32': (8.3, -5.725, 90), 'C39': (9.5, -5.725, 90),
            'C33': (14.6, -0.22, 90), 'C34': (11.9, 3.125, 270), 'C30': (13.5, 4.63, 0)},
 'xtal':   {'Y1': (8.3, -7.725, 0), 'Y2': (8.7, 4.5, 90)},
 'ble':    {'L4': (10.3, -5.725, 90), 'L5': (10.3, -7.225, 90), 'L6': (10.3, -8.725, 90),
            'C40': (11.45, -6.475, 0), 'C41': (11.45, -7.975, 0), 'C42': (11.45, -9.1, 0), 'J2': (10.3, -12.105, 0)},
 'reset':  {'C44': (12.95, -6.6, 0), 'R33': (14.2, -7.4, 180), 'C45': (14.2, -8.255, 180), 'R34': (14.0, -9.3, 0)},
 'mdmif':  {'R71': (6.29, -0.6, 270), 'R70': (6.29, 0.9, 270), 'R69': (6.29, 2.4, 270), 'R68': (6.29, 3.9, 270),
            'R72': (12.7, 3.125, 270), 'R73': (13.5, 3.125, 270), 'Q1': (6.6, 5.6, 0), 'R66': (6.27, 7.5, 90), 'R67': (6.27, 9.46, 90)},
 'flash':  {'U8': (11.355, 10.605, 0), 'C43': (14.2, 6.3, 90), 'R32': (12.5, 6.6, 0), 'R30': (7.25, 8.5, 90), 'R31': (6.27, 11.42, 90)},
 'i2c':    {'R90': (11.0, 4.4, 0), 'R91': (11.0, 5.45, 0)},
 'sim1':   {'R21': (4.0, 13.45, 0), 'R22': (2.0, 13.45, 180), 'R23': (0.0, 13.45, 180),
            'C23': (-4.4, 13.45, 0), 'C24': (-5.9, 13.45, 0), 'C25': (-7.395, 13.45, 0), 'C26': (-2.9, 13.45, 0), 'R27': (-9.495, 13.45, 0)},
}
P = {r: v for g in G.values() for r, v in g.items()}

def rot(x, y, a):  # KiCad: positive angle = CCW on screen (y down)
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return (x * c + y * s, -x * s + y * c)

def box(r):
    x, y, a = P[r]; l, t, rr, b = d[r]['cy']
    pts = [rot(px, py, a) for px in (l, rr) for py in (t, b)]
    xs = [p[0] + x for p in pts]; ys = [p[1] + y for p in pts]
    return min(xs), min(ys), max(xs), max(ys)

def pad(r, n):
    x, y, a = P[r]
    for p in d[r]['pads']:
        if p['n'] == n:
            px, py = rot(p['x'], p['y'], a); return round(px + x, 3), round(py + y, 3)

def check():
    miss = set(d) - set(P); assert not miss, miss
    refs = [r for r in P if r != 'J20']; bad = 0
    for i, a in enumerate(refs):
        A = box(a)
        # ponytail: keep-in as a plain rectangle + pad-free corner zones; no polygon maths
        if not (-15.001 <= A[0] and A[2] <= 15.001 and -14.001 <= A[1] and A[3] <= 14.001):
            corner = (abs(A[0]) >= 9.26 and abs(A[2]) >= 9.26 and A[0] * A[2] > 0 and abs(A[1]) <= 15.3 and abs(A[3]) <= 15.3 and abs(A[0]) <= 15.001 and abs(A[2]) <= 15.001) or \
                     (abs(A[1]) >= 9.26 and abs(A[3]) >= 9.26 and A[1] * A[3] > 0 and abs(A[0]) <= 16.0 and abs(A[2]) <= 16.0 and abs(A[1]) <= 14.001 and abs(A[3]) <= 14.001) or \
                     (min(abs(A[0]), abs(A[2])) >= 9.26 and min(abs(A[1]), abs(A[3])) >= 9.26 and max(abs(A[0]), abs(A[2])) <= 16.0 and max(abs(A[1]), abs(A[3])) <= 15.3)
            print('KEEPIN', a, [round(v, 3) for v in A], 'corner-ok' if corner else 'VIOLATION'); bad += not corner
        for b in refs[i + 1:]:
            B = box(b)
            if A[0] < B[2] - 1e-6 and B[0] < A[2] - 1e-6 and A[1] < B[3] - 1e-6 and B[1] < A[3] - 1e-6:
                print('OVERLAP', a, b, [round(v, 3) for v in A], [round(v, 3) for v in B]); bad += 1
    return bad

if __name__ == '__main__':
    bad = check(); print('problems:', bad)
    out = {g: {r: {'x': round(OX + x, 4), 'y': round(OY + y, 4), 'rotation': a} for r, (x, y, a) in m.items()} for g, m in G.items()}
    json.dump(out, open('logs/moves.json', 'w'))
    if len(sys.argv) > 1:
        for q in sys.argv[1:]:
            r, n = q.split('.'); print(q, pad(r, n), d[r]['pads'][[p['n'] for p in d[r]['pads']].index(n)]['net'])
