"""order.json for frames: PackSolver2's real order (copper-pad count desc, ties in
circuit order) and the autorouter's trace output order mapped to KiCad nets.
usage: make_order.py RUNCFG.json RUNDIR"""
import json, sys
cfg, rundir = json.load(open(sys.argv[1])), sys.argv[2]
fps = json.load(open("board.json"))["footprints"]
order = cfg.get("order", [])
rank = lambda r: order.index(r) if r in order else len(order)
fps.sort(key=lambda f: rank(f["ref"]))                      # circuit (JSX) order
packed = sorted([f for f in fps if f["ref"] != "J20"], key=lambda f: -len(f["pads"]))  # stable
cj = json.load(open(f"{rundir}/c1.circuit.json"))
pm = json.load(open(f"{rundir}/pinmap.json"))
kicad = {v: k for k, v in pm["netId"].items()}
src_net = {e["source_net_id"]: e["name"] for e in cj if e["type"] == "source_net"}
trace_net = {}
for e in cj:
    if e["type"] == "source_trace":
        ids = e.get("connected_source_net_ids") or []
        if ids:
            trace_net[e["source_trace_id"]] = src_net.get(ids[0])
net_order = []
for e in cj:
    if e["type"] == "pcb_trace":
        n = trace_net.get(e.get("source_trace_id")) or (e.get("pcb_trace_id", "").split("_mst")[0])
        n = kicad.get(n, kicad.get(src_net.get(n, ""), n))
        if n not in net_order:
            net_order.append(n)
json.dump({"place_order": ["J20"] + [f["ref"] for f in packed], "net_order": net_order}, open(f"{rundir}/order.json", "w"), indent=0)
print(len(packed), "parts;", len(net_order), "nets in route order; first:", net_order[:5])
