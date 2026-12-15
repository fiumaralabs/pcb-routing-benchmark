"""Pack-only sweep over packer settings (order / gap / strategy); prints one score line per variant.
usage: explore.py [name-prefix-filter]"""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
M = ["U3", "J1", "C1", "C4", "C5", "C6", "C7", "C2", "C3"]
H = ["U5", "L4", "C40", "L5", "C41", "L6", "C42", "J2", "C36", "C37", "C39", "C35", "C31", "C32", "C33", "C34", "C30", "FB2", "L3", "Y1", "Y2", "C45", "R34", "R33", "C44"]
G = ["U10", "J10", "C80", "C81", "R80", "R81"]
F = ["U8", "C43", "R30", "R31", "R32"]
P = ["U1", "L1", "C8", "C9"]
ICS = ["U3", "U10", "U5", "U8", "U1"]
RFS = ["J1", "L4", "C40", "L5", "C41", "L6", "C42", "J2", "J10"]
sat = lambda g: g[1:]
rest = lambda used, g: [x for x in g if x not in used]
ORD = {
    "o0": None,
    "o1": M + H + G + F + P,
    "o2": ICS + sat(M) + sat(H) + sat(G) + sat(F) + sat(P),
    "o3": ["J1", "U3"] + M[2:] + H + G + F + P,
    "o4": H + M + G + F + P,
    "o5": M + G + H + F + P,
    "o6": P + M + H + G + F,
    "o7": ICS + RFS + rest(RFS, sat(M) + sat(H) + sat(G) + sat(F) + sat(P)),
    "o8": ["U3", "J1", "U5"] + H[1:8] + ["U10", "J10", "U8", "U1"] + M[2:] + H[8:] + G[2:] + sat(F) + sat(P),
}
V = {}
for o, lst in ORD.items():
    for gap in (0.1, 0.05):
        V[f"{o}g{gap}"] = {"gap": gap, **({"order": lst} if lst else {})}
for st in ("minimum_sum_distance_to_network", "minimum_closest_sum_squared_distance", "shortest_connection_along_outline"):
    V[f"o2g0.1{st[:11]}{st[-7:]}"] = {"gap": 0.1, "order": ORD["o2"], "strategy": st}
flt = sys.argv[1] if len(sys.argv) > 1 else ""
def run(item):
    name, cfg = item
    cfg = {"tag": "x_" + name, "noroute": True, **cfg}
    r = subprocess.run(["/run/current-system/sw/bin/bun", "run", "gen.jsx"], env={**os.environ, "CFG": json.dumps(cfg)}, capture_output=True, text=True, timeout=300)
    tail = [l for l in r.stdout.splitlines() if l.startswith("courtyards") or "packing" in l.lower() or "MISPLACED" in l]
    try:
        sc = subprocess.run([sys.executable, "score.py", "runs/x_" + name], capture_output=True, text=True).stdout.strip()
    except Exception as e:
        sc = repr(e)
    return f"{sc} | {' ; '.join(t[:110] for t in tail)}"
with ThreadPoolExecutor(8) as ex:
    for line in ex.map(run, [kv for kv in V.items() if kv[0].startswith(flt)]):
        print(line)
