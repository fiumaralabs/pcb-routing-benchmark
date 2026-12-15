# check: real pad positions on the board == place.py prediction (rotation convention)
import json, sys
sys.path.insert(0, 'scripts')
import place
real = json.load(open('logs/dump1.json'))['fps']
bad = 0
for r in place.P:
    fx, fy = real[r]['x'], real[r]['y']
    for p0, p1 in zip(place.d[r]['pads'], real[r]['pads']):
        ex, ey = place.pad(r, p0['n']) if p0['n'] else (None, None)
        if ex is None: continue
        # ponytail: pads with duplicate numbers resolve to the first one; compare only when unique
        if [q['n'] for q in place.d[r]['pads']].count(p0['n']) > 1: continue
        ax, ay = round(fx + p1['x'] - 100, 3), round(fy + p1['y'] - 100, 3)
        if abs(ax - ex) > 0.002 or abs(ay - ey) > 0.002:
            bad += 1
            if bad < 6: print('MISMATCH', r, p0['n'], (ex, ey), (ax, ay))
print('pad mismatches:', bad)
assert bad == 0
