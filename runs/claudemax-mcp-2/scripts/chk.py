from chklib import *
net = sys.argv[1]; bad = 0
for spec in sys.argv[2:]:
    f = spec.split()
    if f[0] == "via":
        r = check("via", set(CU), (float(f[1]), float(f[2])), net, 0.15)
    else:
        lay = f[1]; x1, y1, x2, y2, w = map(float, f[2:7]); r = check("seg", {lay}, (x1, y1, x2, y2), net, w/2)
    print(("OK  " if not r else "BAD ") + spec, r if r else ""); bad += bool(r)
sys.exit(1 if bad else 0)
