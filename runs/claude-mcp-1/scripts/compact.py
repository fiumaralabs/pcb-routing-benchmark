import json, sys
def merge(segs):
    out = []
    for s in segs:
        if s["start"] == s["end"]: continue
        if out and out[-1]["layer"] == s["layer"] and out[-1]["end"] == s["start"]:
            a, b, c = out[-1]["start"], s["start"], s["end"]
            cr = (b[0]-a[0])*(c[1]-b[1]) - (b[1]-a[1])*(c[0]-b[0])
            if abs(cr) < 1e-9: out[-1] = {"layer": s["layer"], "start": a, "end": c}; continue
        out.append(dict(s))
    return out
n = 0
for j in json.load(open(sys.argv[1])):
    segs = merge(j["segments"]); n += len(segs) + len(j["vias"])
    print("NET", j["net"])
    for v in j["vias"]: print("  VIA", v)
    for s in segs: print("  ", s["layer"], s["start"], s["end"])
print("calls", n)
