"""Pack-only sweep: every permutation of the five functional groups x intra-group variants x pack gap.
Each variant is one run of tscircuit's packer (gen.jsx, noroute); results ranked by a placement score."""
import itertools, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
CAPS3 = ["C1", "C4", "C5", "C6", "C7", "C2", "C3"]
RFH = ["L4", "L5", "C40", "C41", "L6", "J2", "C42"]  # series elements before the shunt caps that hang off them
DECH = ["C36", "C37", "C39", "C35", "C31", "C32", "C33", "C34", "C30", "FB2", "L3", "Y1", "Y2", "C45", "R34", "R33", "C44"]
GR = {
    "M": [["U3", "J1"] + CAPS3, ["U3"] + CAPS3 + ["J1"]],
    "H": [["U5"] + RFH + DECH, ["U5"] + DECH[:9] + RFH + DECH[9:]],
    "G": [["U10", "J10", "C80", "C81", "R80", "R81"]],
    "F": [["U8", "C43", "R30", "R31", "R32"]],
    "P": [["U1", "L1", "C8", "C9"]],
}
V = {}
for perm in itertools.permutations("MHGFP"):
    for mi in range(2):
        for hi in range(2):
            for gap in (0.1, 0.06):
                order = sum((GR[g][{"M": mi, "H": hi}.get(g, 0)] for g in perm), [])
                V[f"{''.join(perm)}{mi}{hi}g{gap}"] = {"gap": gap, "order": order}
def run(item):
    name, cfg = item
    cfg = {"tag": "y_" + name, "noroute": True, **cfg}
    try:
        r = subprocess.run(["/run/current-system/sw/bin/bun", "run", "gen.jsx"], env={**os.environ, "CFG": json.dumps(cfg)}, capture_output=True, text=True, timeout=120)
        ok = "overlaps 0 outside_keepin 0" in r.stdout and "MISPLACED" not in r.stdout
        s = json.loads(subprocess.run([sys.executable, "score.py", "runs/y_" + name], capture_output=True, text=True).stdout)
    except Exception as e:
        return None
    for f in os.listdir("runs/y_" + name):  # keep the sweep small on disk
        if f.startswith("packinput"): os.remove(f"runs/y_{name}/{f}")
    if not ok or s["pack_err"]: return None
    s["J"] = round(s["rf_total"] + 4 * s["dec_med"] + s["dec_u3"] + 0.02 * s["sig_mst"], 1)
    return s
with ThreadPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 8) as ex:
    res = [s for s in ex.map(run, V.items()) if s]
res.sort(key=lambda s: s["J"])
json.dump(res, open("explore2.json", "w"))
print(len(res), "valid of", len(V))
for s in res[:25]:
    print(s["J"], s["tag"], "dec", s["dec_med"], s["dec_max"], "u3", s["dec_u3"], "rf", s["rf_total"], list(s["rf"].values()), "mst", s["sig_mst"])
