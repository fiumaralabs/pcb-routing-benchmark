"""Reconstructed routing reveal: Freerouting only returns a final session, so replay its copper
net by net onto the pre-route board (frames marked reconstructed)."""
import sys
sys.path.insert(0, '/benchmark/runs/claudemax-script-2/scripts')
from common import *
pre, routed = sys.argv[1:3]
b = pcbnew.LoadBoard(pre)
r = pcbnew.LoadBoard(routed)
have = {(t.GetStart().x, t.GetStart().y, t.GetEnd().x, t.GetEnd().y, t.GetLayer()) for t in b.GetTracks()}
new = [t for t in r.GetTracks() if (t.GetStart().x, t.GetStart().y, t.GetEnd().x, t.GetEnd().y, t.GetLayer()) not in have]
bynet = {}
for t in new:
    bynet.setdefault(t.GetNetname(), []).append(t)
# signal nets first (short to long), then power, GND fan-out last in chunks
def key(n):
    return (n == 'GND', n in ('VIN', 'VDD_HOST_1V8'), len(bynet[n]))
order = sorted(bynet, key=key)
steps = []
for n in order:
    items = bynet[n]
    if n == 'GND':
        for i in range(0, len(items), 25):
            steps.append((f'GND fan-out {i//25 + 1}', items[i:i + 25]))
    else:
        steps.append((n, items))
for name, items in steps:
    for t in items:
        c = t.Duplicate()
        b.Add(c)
    snap(b, 'route', name, placed=78, unrouted=None, reconstructed=True)
print('reveal frames', len(steps))
