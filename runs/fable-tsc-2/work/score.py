"""Placement score from a tscircuit circuit.json (no KiCad needed): decoupling distance, RF airline, ratsnest MST.
usage: score.py runs/<tag>   (prints one JSON line)"""
import collections, json, math, statistics, sys
d = sys.argv[1]
cj = json.load(open(d + "/circuit.json")); pmj = json.load(open(d + "/pinmap.json")); pm = pmj["pinmap"]
by = collections.defaultdict(list)
for e in cj: by[e["type"]].append(e)
sc = {e["source_component_id"]: e["name"] for e in by["source_component"]}
sp = {e["source_port_id"]: e for e in by["source_port"]}
pp = {e["pcb_port_id"]: e for e in by["pcb_port"]}
pos = {}  # "REF.num" -> [(x, y)]
for e in by["pcb_smtpad"] + by["pcb_plated_hole"]:
    s = sp[pp[e["pcb_port_id"]]["source_port_id"]]; m = pm[f'{sc[s["source_component_id"]]}.{s["name"]}']
    pos.setdefault(f'{m["ref"]}.{m["num"]}', []).append((e["x"], e["y"]))
board = json.load(open("board.json")); nets = collections.defaultdict(list)
for f in board:
    for p in f["pads"]:
        if p["layers"] and p["net"] and not p["net"].startswith("unconnected"): nets[p["net"]].append(f'{f["ref"]}.{p["num"]}')
dist = lambda a, b: min(math.dist(p, q) for p in pos[a] for q in pos[b])
dec = {}
for cap, tgt in pmj["decouple"].items():
    if not cap.startswith("C"): continue
    tn = next(n for n, ps in nets.items() if tgt in ps)
    dec[cap] = round(dist(next(p for p in nets[tn] if p.startswith(cap + ".")), tgt), 2)
def mst(ps):
    ps = [q for p in dict.fromkeys(ps) for q in pos[p][:1]]; tot = 0; todo = ps[1:]; best = [math.dist(ps[0], q) for q in todo]
    while todo:
        i = min(range(len(todo)), key=best.__getitem__); tot += best[i]; q = todo.pop(i); best.pop(i)
        best = [min(b, math.dist(q, t)) for b, t in zip(best, todo)]
    return tot
rf = {n.split("/")[-1]: round(mst(nets[n]), 2) for n in pmj["rf"]}
placed = sum(1 for e in by["pcb_component"] if e.get("position_mode") == "packed" or True)
print(json.dumps({"tag": d.split("/")[-1], "pack_err": len(by["pcb_packing_error"]) + len(by["pcb_placement_error"]), "dec_med": statistics.median(dec.values()), "dec_max": max(dec.values()),
                  "dec_u3": round(statistics.mean(v for k, v in dec.items() if k in "C1 C2 C3 C4 C5 C6 C7".split()), 1), "rf_total": round(sum(rf.values()), 1), "rf": rf,
                  "sig_mst": round(sum(mst(ps) for n, ps in nets.items() if n not in ("GND",)), 0), "gnd_mst": round(mst(nets["GND"]), 0)}))
