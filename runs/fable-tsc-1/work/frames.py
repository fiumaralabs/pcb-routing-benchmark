# frames.py RUN [route_frames] — plan of reveal frames for a finished tscircuit run: one frame.sh argument line per frame
# (placement in pack order, then traces in router output order, then the GND pours). The tool returns only the final board,
# so every frame is a partial import of that final result ("reconstructed": true); t is spread over the real phase times.
import json, sys, shlex, re
run = sys.argv[1]; nroute = int(sys.argv[2]) if len(sys.argv) > 2 else 200
cj = json.load(open(f"work/{run}.json")); meta = json.load(open(f"work/{run}.meta.json"))
B = json.load(open("work/board.json"))
npads = {f["ref"]: sum(1 for p in f["pads"] if any(l.endswith(".Cu") for l in p["layers"])) for f in B["footprints"]}
order = sorted([r for r in meta["order"] if not r.startswith("J20")], key=lambda r: -npads[r])  # packer: pad count, ties in JSX order
json.dump({"order": order}, open(f"frames/order.json", "w"))
ev = {}
for l in open(f"work/{run}.events.jsonl"):  # lines are cut at 2000 chars: take only the head
    m = re.match(r'\{"t":([0-9.]+),"e":"([a-z:]+)"', l)
    if m and m[2] != "autorouting:progress": ev[m[2]] = float(m[1])
p0, p1 = ev["packing:start"], ev["packing:end"]; r0, r1 = ev["autorouting:start"], ev["autorouting:end"]
ntr = sum(1 for e in cj if e["type"] == "pcb_trace")
lines = [(0, "place", p0, "pin J20 (castellation ring) at the board centre", ["parts=0", "upto=0", "zones=0"])]
for i, ref in enumerate(order, 1):
    lines.append((len(lines), "place", p0 + (p1 - p0) * i / len(order), f"pack {ref}", [f"parts={i}", "upto=0", "zones=0"]))
steps = sorted({round(ntr * k / nroute) for k in range(1, nroute + 1)} - {0})
for n in steps:
    lines.append((len(lines), "route", r0 + (r1 - r0) * n / ntr, f"autorouter traces 1-{n} of {ntr}", [f"upto={n}", "zones=0"]))
lines.append((len(lines), "pour", r1 + 1, "GND pours filled (F.Cu, In1.Cu, B.Cu)", []))
for n, phase, t, step, args in lines:
    print(" ".join(shlex.quote(str(x)) for x in [f"{n:04d}", phase, round(t, 2), run, step, f"order=frames/order.json", *args]))
