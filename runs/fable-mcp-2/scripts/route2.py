# GND vias (RF flanking, IC ground pads, decoupling caps) checked with route1's checker
# against pads and every earlier hand route; prints only the new ops (abs mm)
import sys
import route1 as r
for g in ('rf', 'vin', 'buck', 'vdd', 'gndcaps'): r.group(g)
n0 = len(r.ops)
G = r.GND
VIAS = {
    'rf':   [(3.3, -12.4), (3.4, -11.0), (-10.75, -4.1), (-9.25, -4.1), (11.77, -7.225), (11.77, -8.54), (9.7, -9.4)],
    'u5ep': [(9.6, -2.2), (11.4, -2.2), (9.6, -.4), (11.4, -.4)],
    'u3':   [(-5.2, 5.1), (-3.4, 5.1), (-1.6, 5.1), (-5.2, 3.3), (-3.4, 3.3), (-1.6, 3.3)],
    'u8ep': [(10.7, 10.6), (12.0, 10.6)],
    'caps': [(7.8, -6.045), (9.5, -6.6), (11.4, 3.545), (14.6, -1.15), (14.2, 5.35), (-1.25, -7.145), (-3.75, -11.705), (3.0, -5.65),
             (-2.8, -7.55), (-4.0, -7.55), (4.5, -7.55), (5.3, -9.05), (5.7, -2.42), (13.25, -8.255), (13.27, -6.0), (6.9, -8.275)],
    'ufl':  [(-11.475, -7.4), (-8.525, -7.4), (8.825, -12.6), (11.775, -12.6), (6.4, -13.18), (6.4, -10.23)],
}
for k in sys.argv[1:] or VIAS:
    for p in VIAS[k]: r.via(G, p)
r.seg(G, .2, (7.562, -1.9), (8.4, -1.9)); r.seg(G, .2, (9.9, -4.237), (9.9, -3.4)); r.seg(G, .25, (8.505, 12.51), (9.9, 12.51))
print('new ops', len(r.ops) - n0, 'problems', r.check())
A = lambda p: {'x': round(p[0] + 100, 4), 'y': round(p[1] + 100, 4)}
for o in r.ops[n0:]:
    print(o[0], o[1], *([o[3], A(o[4]), A(o[5])] if o[0] == 't' else [A(o[2])]))
