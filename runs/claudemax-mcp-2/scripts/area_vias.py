# read-only: legal GND via spots inside a rectangle (all-layer clearance incl. hole clearance)
import chklib, sys
from chklib import *
x0, y0, x1, y1, step = map(float, sys.argv[1:6])
ALL = list(chklib.items)
chklib.items[:] = [it for it in ALL if (min(it[2][0], it[2][2] if it[1] in ("pad","trk") else it[2][0]) < x1 + 1.5 and max(it[2][0], it[2][2] if it[1] in ("pad","trk") else it[2][0]) > x0 - 1.5 and min(it[2][1], it[2][3] if it[1] in ("pad","trk") else it[2][1]) < y1 + 1.5 and max(it[2][1], it[2][3] if it[1] in ("pad","trk") else it[2][1]) > y0 - 1.5)]
ok = []
y = y0
while y <= y1 + 1e-9:
    x = x0
    while x <= x1 + 1e-9:
        if not check("via", set(CU), (x, y), "GND", 0.15): ok.append((round(x, 2), round(y, 2)))
        x += step
    y += step
print(len(ok), ok)
