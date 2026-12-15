# read-only: run A* for a net, merge collinear points, verify each segment with exact geometry.
import sys, subprocess, math
PY = "/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3"
net, lay, x1, y1, x2, y2, w = sys.argv[1:8]
out = subprocess.run([PY, "astar.py", net, lay, x1, y1, x2, y2, w] + sys.argv[8:], capture_output=True, text=True).stdout.split("\n")
if not out[0].startswith("PATH"): print("FAIL", out[0]); sys.exit(1)
pts = [tuple(map(float, p.split(","))) for p in out[1].split()]
m = [pts[0]]
for k in range(1, len(pts) - 1):
    a, b, c = m[-1], pts[k], pts[k + 1]
    if abs((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])) > 1e-9: m.append(b)
m.append(pts[-1])
segs = ["seg %s %.3f %.3f %.3f %.3f %s" % (lay, m[k][0], m[k][1], m[k+1][0], m[k+1][1], w) for k in range(len(m) - 1)]
r = subprocess.run([PY, "chk.py", net] + segs, capture_output=True, text=True).stdout
print(out[0], "merged:", len(m) - 1); print(r.strip())
print("POINTS", " ".join("%.3f,%.3f" % p for p in m))
