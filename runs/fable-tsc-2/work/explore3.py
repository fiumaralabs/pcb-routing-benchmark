"""Re-pack the best orders of explore2 with the final netlist options (top GND pour -> U.FL GND pads left to the pour;
optionally J20 GND pads left to the plane). usage: explore3.py <top N>"""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
top = json.load(open("explore2.json"))[: int(sys.argv[1])]
P = [{"layer": "inner1", "unbroken": True}, {"layer": "top"}]
V = {}
for s in top:
    src = s["tag"]  # y_<perm><mi><hi>g<gap>
    gap = float(src.split("g")[-1])
    for j in (True, False):
        V[f"z_{src[2:]}{'' if j else 'n'}"] = {"gap": gap, "orderFrom": src, "pours": P, "j20gnd": j, "noroute": True}
def run(item):
    tag, cfg = item
    r = subprocess.run(["./run.sh", tag, json.dumps(cfg)], capture_output=True, text=True, timeout=120)
    out = open(f"../logs/{tag}.out").read()
    for f in (f"../logs/{tag}.out", f"../logs/{tag}.err"): os.remove(f)
    if "overlaps 0 outside_keepin 0" not in out or "MISPLACED" in out: return None
    s = json.loads(subprocess.run([sys.executable, "score.py", "runs/" + tag], capture_output=True, text=True).stdout)
    if s["pack_err"]: return None
    s["J"] = round(s["rf_total"] + 4 * s["dec_med"] + s["dec_u3"] + 0.02 * s["sig_mst"], 1)
    return s
with ThreadPoolExecutor(12) as ex:
    res = sorted((s for s in ex.map(run, V.items()) if s), key=lambda s: s["J"])
json.dump(res, open("explore3.json", "w"))
print(len(res), "valid of", len(V))
for s in res[:30]:
    print(s["J"], s["tag"], "dec", s["dec_med"], s["dec_max"], "u3", s["dec_u3"], "rf", s["rf_total"], list(s["rf"].values()), "mst", s["sig_mst"])
