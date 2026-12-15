"""Import a tscircuit circuit.json onto the input KiCad board (conversion only).
Footprint positions/rotations, tracks, vias, pours and the outline all come from circuit.json;
J20 stays where the input board has it (the circuit pins it there).
usage: imp.py circuit.json pinmap.json in.kicad_pcb out.kicad_pcb [max_components] [max_traces]"""
import collections, json, math, os, sys
import pcbnew

MM, TO = pcbnew.FromMM, pcbnew.ToMM
cj_path, pinmap_path, src, dst = sys.argv[1:5]
max_comp = int(sys.argv[5]) if len(sys.argv) > 5 else 10**9  # reveal frames: first N packed parts
max_tr = int(sys.argv[6]) if len(sys.argv) > 6 else 10**9  # reveal frames: first N routed traces
cj = json.load(open(cj_path))
pm = json.load(open(pinmap_path))["pinmap"]
by = collections.defaultdict(list)
for e in cj:
    by[e["type"]].append(e)
idx = lambda t, k: {e[k]: e for e in by[t]}
scomp, sport, pport = idx("source_component", "source_component_id"), idx("source_port", "source_port_id"), idx("pcb_port", "pcb_port_id")

b = pcbnew.LoadBoard(src)
fps = {f.GetReference(): f for f in b.GetFootprints()}
j20 = fps["J20"].GetPosition()
K = lambda x, y: pcbnew.VECTOR2I(j20.x + MM(x), j20.y - MM(y))  # tscircuit (y up, J20 origin) -> KiCad


def port_ref(pcb_port_id):
    sp = sport[pport[pcb_port_id]["source_port_id"]]
    m = pm[f'{scomp[sp["source_component_id"]]["name"]}.{sp["name"]}']
    return m["ref"], m["num"]


def copper(fp):
    return [p for p in fp.Pads() if any(pcbnew.IsCopperLayer(l) for l in p.GetLayerSet().Seq())]


# ---- placement
pads_of = collections.defaultdict(list)
for e in by["pcb_smtpad"] + by["pcb_plated_hole"]:
    pads_of[e["pcb_component_id"]].append(e)
placed, worst, bad = 0, 0.0, []
order = json.load(open(cj_path.replace("circuit.json", "order.json"))) if max_comp < 10**9 else None
for pc in by["pcb_component"]:
    name = scomp[pc["source_component_id"]]["name"]
    fp = fps["J20" if name.startswith("J20") else name]
    if not name.startswith("J20"):
        if order is not None and order.index(name) >= max_comp:
            continue  # stays parked off-board in this frame
        fp.SetOrientationDegrees(round(pc["rotation"]) % 360)
        e = next(e for e in pads_of[pc["pcb_component_id"]] if port_ref(e["pcb_port_id"])[1] in ("1", "A1"))
        kp = next(p for p in copper(fp) if p.GetNumber() == port_ref(e["pcb_port_id"])[1])
        fp.Move(K(e["x"], e["y"]) - kp.GetBoundingBox().Centre())  # bbox centre: L1's custom pads are modelled by their bbox
        placed += 1
    # every tscircuit pad must sit on a KiCad pad with the same number
    for e in pads_of[pc["pcb_component_id"]]:
        want = K(e["x"], e["y"])
        num = port_ref(e["pcb_port_id"])[1]
        d = min((math.hypot(p.GetBoundingBox().Centre().x - want.x, p.GetBoundingBox().Centre().y - want.y) for p in copper(fp) if p.GetNumber() == num), default=1e12)
        worst = max(worst, TO(int(d)))
        if d > 2000:
            bad.append((name, num, TO(int(d))))
print("placed", placed, "pad position worst residual mm", round(worst, 4), "bad", bad[:8], len(bad))
assert not bad, "pad mapping mismatch"

# ---- outline (pcb_board)
bd = by["pcb_board"][0]
r = pcbnew.PCB_SHAPE(b)
r.SetShape(pcbnew.SHAPE_T_RECT)
r.SetStart(K(bd["center"]["x"] - bd["width"] / 2, bd["center"]["y"] + bd["height"] / 2))
r.SetEnd(K(bd["center"]["x"] + bd["width"] / 2, bd["center"]["y"] - bd["height"] / 2))
r.SetLayer(pcbnew.Edge_Cuts)
r.SetWidth(MM(0.05))
b.Add(r)

# ---- copper
LAYER = {"top": pcbnew.F_Cu, "inner1": pcbnew.In1_Cu, "inner2": pcbnew.In2_Cu, "inner3": pcbnew.In3_Cu, "inner4": pcbnew.In4_Cu, "bottom": pcbnew.B_Cu}


def net_of(pcb_port_id):
    ref, num = port_ref(pcb_port_id)
    return next(p for p in fps[ref].Pads() if p.GetNumber() == num).GetNet()


trace_net, nseg, nvia, mixed = {}, 0, 0, 0
for i, t in enumerate(by["pcb_trace"]):
    if i >= max_tr:
        break
    ports = list(t.get("connectsTo") or []) + [p[k] for p in t["route"] for k in ("start_pcb_port_id", "end_pcb_port_id") if k in p]
    nets = {net_of(p).GetNetname() for p in ports if p in pport}
    mixed += len(nets) != 1
    net = net_of(next(p for p in ports if p in pport))
    trace_net[t["pcb_trace_id"]] = net
    for a, c in zip(t["route"], t["route"][1:]):
        if a["route_type"] == c["route_type"] == "wire" and a["layer"] == c["layer"]:
            p, q = K(a["x"], a["y"]), K(c["x"], c["y"])
            if p == q:
                continue
            s = pcbnew.PCB_TRACK(b)
            s.SetStart(p)
            s.SetEnd(q)
            s.SetWidth(MM(min(a["width"], c["width"])))
            s.SetLayer(LAYER[a["layer"]])
            s.SetNet(net)
            b.Add(s)
            nseg += 1
for v in by["pcb_via"]:
    net = trace_net.get(v.get("pcb_trace_id"))
    if net is None:
        if max_tr < 10**9:
            continue
        raise SystemExit(f"via without trace: {v}")
    k = pcbnew.PCB_VIA(b)
    k.SetViaType(pcbnew.VIATYPE_THROUGH)
    k.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
    k.SetPosition(K(v["x"], v["y"]))
    k.SetWidth(pcbnew.F_Cu, MM(v["outer_diameter"]))
    k.SetDrill(MM(v["hole_diameter"]))
    k.SetNet(net)
    b.Add(k)
    nvia += 1
print("segments", nseg, "vias", nvia, "traces with mixed nets", mixed)

# ---- pours (pcb_copper_pour -> filled zone on the same layer/net, refilled by KiCad)
npour = 0
if max_tr >= 10**9:
    snet = idx("source_net", "source_net_id")
    for cp in by["pcb_copper_pour"]:
        layer = LAYER[cp["layer"]]
        if any(z.GetLayer() == layer for z in b.Zones()):
            continue  # one zone per layer; tscircuit emits one element per island
        z = pcbnew.ZONE(b)
        z.SetLayer(layer)
        z.SetNet(b.FindNet("GND"))
        o = z.Outline()
        o.NewOutline()
        for x, y in ((-1, 1), (1, 1), (1, -1), (-1, -1)):
            o.Append(K(bd["center"]["x"] + x * bd["width"] / 2, bd["center"]["y"] + y * bd["height"] / 2))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        z.SetMinThickness(MM(float(os.environ.get("ZMIN", 0.15))))
        z.SetAssignedPriority(0)
        z.SetLocalClearance(MM(float(os.environ.get("ZCLR", 0.15))))  # 0.15 = coplanar gap of the RF50 class (the class clearance applies to RF nets anyway); KiCad refills with the project's rules
        b.Add(z)
        npour += 1
    if npour:
        pcbnew.ZONE_FILLER(b).Fill(b.Zones())
print("zones", npour)
b.BuildConnectivity()
print("unrouted", b.GetConnectivity().GetUnconnectedCount(False))
pcbnew.SaveBoard(dst, b)
