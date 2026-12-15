# import_kicad.py — put a tscircuit result (circuit json) onto the input KiCad board: same footprints, same nets.
# Placement, tracks and vias are copied 1:1 from tscircuit; nothing is moved or re-routed here.
# usage: $KPY import_kicad.py run.json in.kicad_pcb out.kicad_pcb [key=value ...] 2> log
#   upto=N    only the first N tracks (reveal frames)      parts=N  only the first N placed parts (reveal frames)
#   zones=0   skip GND zones                               order=meta.json  pack order for parts=N
import pcbnew, json, sys, math, collections

cj = json.load(open(sys.argv[1]))
board = pcbnew.LoadBoard(sys.argv[2])
opt = dict(a.split("=", 1) for a in sys.argv[4:])
CX, CY = 100.0, 100.0  # board centre on the KiCad page (J20 origin)
mm = pcbnew.FromMM
K = lambda x, y: pcbnew.VECTOR2I(mm(CX + x), mm(CY - y))  # tscircuit y is up, KiCad y is down
LAYER = {"top": pcbnew.F_Cu, "inner1": pcbnew.In1_Cu, "inner2": pcbnew.In2_Cu, "inner3": pcbnew.In3_Cu, "inner4": pcbnew.In4_Cu, "bottom": pcbnew.B_Cu}

by = collections.defaultdict(list)
for e in cj:
    by[e["type"]].append(e)
src = {e["source_component_id"]: e["name"] for e in by["source_component"]}
comp = {e["pcb_component_id"]: src[e["source_component_id"]] for e in by["pcb_component"]}
sport = {e["source_port_id"]: e for e in by["source_port"]}
pport = {e["pcb_port_id"]: e for e in by["pcb_port"]}

def pad_xy(e):
    if "x" in e:
        return e["x"], e["y"]
    xs = [p["x"] for p in e["points"]]; ys = [p["y"] for p in e["points"]]
    return (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2

tpads = collections.defaultdict(list)  # component name -> [(hints, x, y, connectivity key, element)]
for e in by["pcb_smtpad"] + by["pcb_plated_hole"]:
    sp = sport.get(pport.get(e.get("pcb_port_id"), {}).get("source_port_id"), {})
    tpads[comp[e["pcb_component_id"]]].append((set(e.get("port_hints") or []), *pad_xy(e), sp.get("subcircuit_connectivity_map_key"), e))

def has_cu(pad):
    return any(board.GetLayerName(l).endswith(".Cu") for l in pad.GetLayerSet().Seq())

def kpad_center(pad, fp):  # footprint-relative, parked at rot 0; custom pads: polygon bbox centre like pad_xy
    if pad.GetShape(pcbnew.F_Cu) == pcbnew.PAD_SHAPE_CUSTOM:
        bb = pad.GetEffectivePolygon(pcbnew.F_Cu, pcbnew.ERROR_INSIDE).BBox()
        c = bb.Centre()
    else:
        c = pad.GetPosition()
    return pcbnew.ToMM(c.x - fp.GetPosition().x), pcbnew.ToMM(c.y - fp.GetPosition().y)

def strip(pad):
    n = int(pad.GetNumber())
    return "J20R" if pad.GetAttribute() != pcbnew.PAD_ATTRIB_PTH else "J20L" if n <= 14 else "J20B" if n <= 28 else "J20R" if n <= 42 else "J20T"

key2net, net2key, worst = {}, {}, 0.0
order = json.load(open(opt["order"]))["order"] if "order" in opt else None
nparts = int(opt.get("parts", 10**9))
placed = 0
for fp in board.GetFootprints():
    ref = fp.GetReference()
    assert fp.GetOrientationDegrees() == 0 and fp.GetLayer() == pcbnew.F_Cu, ref
    pairs, seen = [], collections.Counter()
    for pad in fp.Pads():
        if not has_cu(pad):
            continue
        num = pad.GetNumber(); seen[num] += 1
        hint = num if ref == "J20" or (seen[num] == 1 and num) else "dup%sx%d" % (num, seen[num])
        name = strip(pad) if ref == "J20" else ref
        m = [t for t in tpads[name] if hint in t[0]]
        assert len(m) == 1, (ref, num, hint, len(m))
        pairs.append((pad, kpad_center(pad, fp), m[0]))
    if order and ref != "J20" and order.index(ref) >= nparts:
        continue  # reveal frame: leave it parked
    # rotation (multiple of 90) + origin that map every KiCad pad onto its tscircuit pad
    best = None
    for rot in (0, 90, 180, 270):
        c, s = round(math.cos(math.radians(rot))), round(math.sin(math.radians(rot)))
        os_ = [(t[1] - (c * kx - s * -ky), t[2] - (s * kx + c * -ky)) for _, (kx, ky), t in pairs]
        ox = sum(o[0] for o in os_) / len(os_); oy = sum(o[1] for o in os_) / len(os_)
        spread = max(math.hypot(o[0] - ox, o[1] - oy) for o in os_)
        if best is None or spread < best[0]:
            best = (spread, rot, ox, oy)
    spread, rot, ox, oy = best
    assert spread < 2e-3, (ref, best)
    assert ref != "J20" or (rot == 0 and abs(ox) < 1e-6 and abs(oy) < 1e-6), (ref, best)
    fp.SetOrientationDegrees(rot)
    fp.SetPosition(K(ox, oy))
    placed += 1
    for pad, _, t in pairs:  # the one check: every pad sits where tscircuit put it, on the same net
        if pad.GetShape(pcbnew.F_Cu) != pcbnew.PAD_SHAPE_CUSTOM:
            d = pad.GetPosition() - K(t[1], t[2])
            worst = max(worst, pcbnew.ToMM(max(abs(d.x), abs(d.y))))
        net = pad.GetNetname()
        if t[3] and net:
            assert key2net.setdefault(t[3], net) == net, (ref, pad.GetNumber(), net, key2net[t[3]])
            assert net2key.setdefault(net, t[3]) == t[3], (ref, pad.GetNumber(), net)
assert worst < 2e-3, worst

# tracks + vias, exactly as routed by the tscircuit autorouter
strace = {e["source_trace_id"]: e for e in by["source_trace"]}
snet = {e["source_net_id"]: e for e in by["source_net"]}
def trace_net(t):
    sid = t.get("source_trace_id") or ""
    for cand in (sid, sid.split("_mst")[0]):
        k = (strace.get(cand) or snet.get(cand) or {}).get("subcircuit_connectivity_map_key")
        if k in key2net:
            return key2net[k]
    k = t.get("subcircuit_connectivity_map_key")
    assert k in key2net, ("no net for trace", t.get("pcb_trace_id"), sid)
    return key2net[k]

upto = int(opt.get("upto", 10**9))
ntracks = nvias = 0
length = 0.0
vianet = {}
for i, t in enumerate(by["pcb_trace"]):
    if i >= upto:
        break
    net = board.FindNet(trace_net(t))
    r = t["route"]
    for a, b in zip(r, r[1:]):
        if a["route_type"] == "wire" and b["route_type"] == "wire" and a["layer"] == b["layer"] and (a["x"], a["y"]) != (b["x"], b["y"]):
            s = pcbnew.PCB_TRACK(board)
            s.SetStart(K(a["x"], a["y"])); s.SetEnd(K(b["x"], b["y"]))
            s.SetWidth(mm(min(a.get("width", 0.127), b.get("width", 0.127)))); s.SetLayer(LAYER[a["layer"]]); s.SetNet(net)
            board.Add(s); ntracks += 1; length += math.hypot(a["x"] - b["x"], a["y"] - b["y"])
    for p in r:
        if p["route_type"] == "via":
            vianet[(round(p["x"], 3), round(p["y"], 3))] = net
    vianet[t["pcb_trace_id"]] = net
for v in by["pcb_via"]:
    net = vianet.get(v.get("pcb_trace_id")) or vianet.get((round(v["x"], 3), round(v["y"], 3)))
    if net is None:
        if upto < 10**9:
            continue
        raise AssertionError(("via without net", v))
    k = pcbnew.PCB_VIA(board)
    k.SetPosition(K(v["x"], v["y"])); k.SetWidth(pcbnew.F_Cu, mm(v["outer_diameter"])); k.SetDrill(mm(v["hole_diameter"]))
    k.SetViaType(pcbnew.VIATYPE_THROUGH); k.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); k.SetNet(net)
    board.Add(k); nvias += 1

# board outline 33 x 31 mm (J20 is sized for it)
W, H = 33.0, 31.0
e = pcbnew.PCB_SHAPE(board); e.SetShape(pcbnew.SHAPE_T_RECT); e.SetLayer(pcbnew.Edge_Cuts)
e.SetStart(K(-W / 2, H / 2)); e.SetEnd(K(W / 2, -H / 2)); e.SetWidth(mm(0.05)); board.Add(e)

# GND zones = the <copperpour connectsTo="net.GND"> layers declared in the tscircuit board; KiCad does the fill
if opt.get("zones", "1") != "0":
    pour_layers = sorted({p["layer"] for p in by["pcb_copper_pour"]} | set(filter(None, opt.get("zonelayers", "").split(","))))
    for name in pour_layers:
        z = pcbnew.ZONE(board); z.SetLayer(LAYER[name]); z.SetNet(board.FindNet("GND"))
        o = z.Outline(); o.NewOutline()
        for x, y in ((-W / 2, -H / 2), (W / 2, -H / 2), (W / 2, H / 2), (-W / 2, H / 2)):
            p = K(x, y); o.Append(p.x, p.y)
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL); z.SetMinThickness(mm(0.1)); z.SetLocalClearance(mm(0.1))
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS); z.SetZoneName("GND_" + name)
        board.Add(z)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())

board.BuildConnectivity()
pcbnew.SaveBoard(sys.argv[3], board)
print(json.dumps({"placed": placed, "tracks": ntracks, "vias": nvias, "length_mm": round(length, 2), "worst_pad_offset_mm": worst,
                  "unrouted": board.GetConnectivity().GetUnconnectedCount(False), "nets_checked": len(key2net)}))
