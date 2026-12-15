"""Reconstructed reveal of the final tscircuit result (the tool returns only the final board): parts appear in the
packer's own order, then traces in the autorouter's output order, then the GND pours.
usage: frames.py <tag> <pack_seconds> <total_seconds> <t0 seconds since contest start>"""
import json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
tag, t_pack, t_total, t0 = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
PY = "/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3"
run, out = f"runs/{tag}", "../frames"
os.makedirs(out, exist_ok=True)
order = json.load(open(f"{run}/order.json"))
ntr = sum(e["type"] == "pcb_trace" for e in json.load(open(f"{run}/circuit.json")))
n = len(order)
steps = [("place", f"pack {order[i - 1]}" if i else "J20 pinned, parts parked", i, 0, t_pack * i / n) for i in range(n + 1)]
steps += [("route", f"autorouter trace {j}/{ntr}", n, j, t_pack + (t_total - t_pack) * j / ntr) for j in list(range(2, ntr, 2)) + [ntr]]
steps += [("pour", "GND pours (In1 plane + F.Cu) filled", n, 10**9, t_total)]
def frame(a):
    k, (phase, step, nc, nt, t) = a
    tmp = f"{out}/tmp_{k:04d}.kicad_pcb"
    r = subprocess.run([PY, "imp.py", f"{run}/circuit.json", f"{run}/pinmap.json", "../input/hardware/c1/c1.kicad_pcb", tmp] + ([str(nc), str(nt)] if nt < 10**9 else []), capture_output=True, text=True)
    g = lambda pat: int(re.search(pat, r.stdout).group(1))
    subprocess.run(["/opt/homebrew/bin/kicad-cli", "pcb", "export", "svg", "--layers", "F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Silkscreen,Edge.Cuts,F.Fab",
                    "--mode-single", "--fit-page-to-board", "--exclude-drawing-sheet", "-o", f"{out}/{k:04d}.svg", tmp], capture_output=True, text=True)
    for f in os.listdir(out):
        if f.startswith(f"tmp_{k:04d}"): os.remove(f"{out}/{f}")
    return {"frame": f"{k:04d}.svg", "t": round(t0 + t, 1), "phase": phase, "step": step, "placed": g(r"placed (\d+)") + 1, "vias": g(r" vias (\d+)"), "unrouted": g(r"unrouted (\d+)"), "reconstructed": True}
with ThreadPoolExecutor(10) as ex:
    rows = list(ex.map(frame, enumerate(steps, 1)))
open(f"{out}/log.jsonl", "w").write("".join(json.dumps(r) + "\n" for r in rows))
assert all(os.path.getsize(f"{out}/{r['frame']}") > 1000 for r in rows)
print(len(rows), "frames", rows[0], rows[n], rows[-2], rows[-1])
