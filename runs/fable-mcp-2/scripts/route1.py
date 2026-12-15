# hand routes (rel mm, origin J20 centre) -> clearance check vs pads/own ops -> logs/ops1.json (abs mm) for the MCP calls
import json, math, sys
d = json.load(open('logs/dump1.json')); f = d['fps']
VIN, VDD, GND, SW = 'VIN', 'VDD_HOST_1V8', 'GND', '/Power/U1_SW'
LTE, GNS = '/Modem and SIM/LTE_ANT', '/GNSS/GNSS_ANT'
HRF, M1, M2, BLE = ['/Host and flash/' + n for n in ('HOST_RF', 'RF_MATCH1', 'RF_MATCH2', 'BLE_UFL')]
ops = []
def seg(net, w, *pts, layer='F.Cu'):
    for a, b in zip(pts, pts[1:]): ops.append(('t', net, layer, w, a, b))
def via(net, p): ops.append(('v', net, p))

def group(name):
    if name == 'rf':
        seg(LTE, .199, (-10, -4.89), (-10, -3.3))
        seg(GNS, .199, (2.9, -11.705), (3.84, -11.705))
        seg(HRF, .199, (10.3, -4.575), (10.3, -5.275))
        seg(M1, .199, (10.3, -6.2), (10.3, -6.475), (10.3, -6.75)); seg(M1, .199, (10.3, -6.475), (11.0, -6.475))
        seg(M2, .199, (10.3, -7.7), (10.3, -7.975), (10.3, -8.25)); seg(M2, .199, (10.3, -7.975), (11.0, -7.975))
        seg(BLE, .199, (10.3, -9.1), (10.3, -10.155)); seg(BLE, .199, (10.3, -9.1), (11.0, -9.1))
    if name == 'vin':
        T = -15.1
        seg(VIN, .5, (-15.9, -1.905), (T, -1.905), (T, -1.0), (T, -.635), (-15.9, -.635))
        seg(VIN, .4, (T, -1.0), (-14.25, -1.0))
        seg(VIN, .5, (T, -.635), (T, 3.455), (-13.775, 3.455))
        seg(VIN, .5, (T, 3.455), (T, 5.77), (-14.282, 5.77), (-13.263, 5.77), (-13.263, 6.73), (-14.282, 6.73), (T, 6.73), (T, 5.77))
        seg(VIN, .5, (T, 6.73), (T, 9.045), (-13.775, 9.045))
        seg(VIN, .5, (-13.263, 5.77), (-12.633, 6.4), (-11.45, 6.4), (-11.45, 7.5))
        via(VIN, (T, -1.27)); via(VIN, (T, 1.6)); via(VIN, (T, 4.6))
    if name == 'buck':
        seg(VIN, .3, (-12.903, -11.3), (-13.55, -11.3), (-14.2, -10.65), (-15.0, -10.65)); via(VIN, (-15.0, -10.65))
        seg(VIN, .25, (-11.477, -10.8), (-11.477, -10.0)); via(VIN, (-11.477, -10.0))
        seg(SW, .3, (-11.477, -11.3), (-10.34, -11.3))
        seg(VDD, .2, (-11.477, -11.8), (-11.477, -12.65)); via(VDD, (-11.477, -12.65))
        seg(VDD, .5, (-7.24, -11.3), (-6.565, -10.625), (-5.89, -10.625), (-5.0, -10.625)); via(VDD, (-5.0, -10.625))
        seg(VDD, .4, (-5.89, -10.625), (-5.89, -9.8)); via(VDD, (-5.89, -9.8))
        seg(GND, .3, (-14.2, -11.8), (-12.903, -11.8))
        seg(GND, .3, (-14.2, -11.975), (-14.2, -12.75)); via(GND, (-14.2, -12.75))
        seg(GND, .25, (-12.903, -10.8), (-12.903, -10.1)); via(GND, (-12.903, -10.1))
        seg(GND, .4, (-5.89, -11.975), (-5.89, -12.75)); via(GND, (-5.89, -12.75))
    if name == 'vdd':
        seg(VDD, .25, (7.3, -5.405), (8.3, -5.405)); via(VDD, (7.8, -5.405))
        seg(VDD, .2, (7.3, -5.405), (7.3, -3.5), (7.3, -3.1))
        seg(VDD, .2, (8.3, -5.405), (8.3, -4.237))
        seg(VDD, .2, (11.9, 1.638), (11.9, 2.805)); seg(VDD, .25, (11.9, 2.805), (11.3, 2.805)); via(VDD, (11.3, 2.805))
        seg(VDD, .2, (13.438, .1), (14.6, .1)); via(VDD, (14.14, .1))
        seg(VDD, .3, (14.2, 6.62), (14.2, 8.7)); via(VDD, (14.2, 7.6))
        seg(VDD, .3, (12.825, 4.63), (12.825, 5.765)); seg(VDD, .25, (11.99, 6.6), (12.825, 5.765)); via(VDD, (12.825, 5.765))
        seg(VDD, .25, (10.49, 4.4), (10.49, 5.45)); via(VDD, (10.49, 4.925))
        seg(VDD, .2, (7.25, 8.82), (7.25, 9.45)); via(VDD, (7.25, 9.45))
        seg(VDD, .2, (6.27, 11.93), (6.27, 12.7)); via(VDD, (6.27, 12.7))
        seg(VDD, .2, (13.49, -9.3), (13.49, -10.05)); via(VDD, (13.49, -10.05))
        seg(VDD, .2, (-10.005, 13.45), (-10.85, 13.45)); via(VDD, (-10.85, 13.45))
        seg(VDD, .2, (.4, -8.205), (.4, -7.145)); seg(VDD, .25, (.4, -7.145), (.4, -6.35)); via(VDD, (.4, -6.35))
        seg(VDD, .2, (-1.1, -11.705), (-2.13, -11.705)); seg(VDD, .25, (-2.13, -11.705), (-2.13, -12.55)); via(VDD, (-2.13, -12.55))
    if name == 'gndcaps':
        seg(GND, .5, (-13.775, .505), (-12.55, .505)); via(GND, (-12.55, .505))
        seg(GND, .5, (-14.282, 4.81), (-13.263, 4.81), (-12.5, 4.81)); via(GND, (-12.5, 4.81))
        seg(GND, .5, (-14.282, 7.69), (-13.263, 7.69), (-12.5, 7.69)); via(GND, (-12.5, 7.69))
        seg(GND, .5, (-13.775, 11.995), (-12.55, 11.995)); via(GND, (-12.55, 11.995))
        seg(GND, .3, (-13.3, -1.0), (-12.7, -1.0)); via(GND, (-12.7, -1.0))

def rect(r, p):
    w, h = (p['h'], p['w']) if round(f[r]['rot']) % 180 == 90 else (p['w'], p['h'])
    x, y = f[r]['x'] + p['x'] - 100, f[r]['y'] + p['y'] - 100
    return x - w / 2, y - h / 2, x + w / 2, y + h / 2
PADS = [(r, p['n'], p['net'], rect(r, p)) for r in f for p in f[r]['pads'] if 'F.Cu' in p['layers']]
def pts(o):
    if o[0] == 'v': return [o[2]], .15
    a, b = o[4], o[5]; n = max(1, int(math.dist(a, b) / .03))
    return [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)], o[3] / 2
def check(need=.15):
    bad = 0
    for i, o in enumerate(ops):
        P, hw = pts(o)
        for r, n, net, (l, t, rr, b) in PADS:
            if net == o[1]: continue
            g = min(math.hypot(max(l - x, 0, x - rr), max(t - y, 0, y - b)) for x, y in P) - hw
            if g < need + (.075 if o[0] == 'v' else 0): print('PAD', o, r, n, net, round(g, 3)); bad += 1
        for q in ops[:i]:
            if q[1] == o[1] or (o[0] == 't' and q[0] == 't' and o[2] != q[2]): continue
            Q, hq = pts(q); g = min(math.dist(a, b) for a in P for b in Q) - hw - hq
            if g < need: print('OP', o, q, round(g, 3)); bad += 1
    return bad

if __name__ == '__main__':
    for g in sys.argv[1:]: group(g)
    print('ops', len(ops), 'problems', check())
    A = lambda p: {'x': round(p[0] + 100, 4), 'y': round(p[1] + 100, 4)}
    for o in ops:
        print(o[0], o[1], *( [o[3], A(o[4]), A(o[5])] if o[0] == 't' else [A(o[2])] ))
