"""Import a tscircuit KiCad export onto the contest's input board.

Only converts: footprint placement (by reference, via a rigid fit of the
exported pads), tracks, vias, zones and the Edge.Cuts outline. Footprints,
pads and nets stay the input board's own.

usage: import_to_kicad.py <tscircuit_export.kicad_pcb> <pinmap.json> <input.kicad_pcb> <out.kicad_pcb>
       [--no-copper] [--no-zones] [--refill]
"""
import json, math, sys
import pcbnew

exp_path, pinmap_path, in_path, out_path = sys.argv[1:5]
flags = set(sys.argv[5:])
mm, MM = pcbnew.ToMM, pcbnew.FromMM

model = {fp["ref"]: fp for fp in json.load(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "board.json")))["footprints"]}
pm = json.load(open(pinmap_path))
net_of_id = {v: k for k, v in pm["netId"].items()}

exp = pcbnew.LoadBoard(exp_path)
board = pcbnew.LoadBoard(in_path)

# board outline (tscircuit board) -> centre
edge = [d for d in exp.GetDrawings() if d.GetLayer() == pcbnew.Edge_Cuts]
xs = [mm(p.x) for d in edge for p in (d.GetStart(), d.GetEnd())]
ys = [mm(p.y) for d in edge for p in (d.GetStart(), d.GetEnd())]
cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2


def cu_pads(fp):
    """exported copper pads by number (paste-only apertures can share numbers)"""
    out = {}
    for p in fp.Pads():
        if p.GetNumber() and len(p.GetLayerSet().CuStack()):
            out.setdefault(p.GetNumber(), p)
    return out


def model_local(p):
    """pad centre exactly as c1.tsx modelled it, KiCad local frame (y down)"""
    if p["shape"] == "circle":
        return p["x"], p["y"]
    l, t, r, b = p["bbox"]
    return (l + r) / 2, (t + b) / 2


def fit(ref, efp):
    """rigid fit (90 deg steps) of model-local pads onto exported absolute pads"""
    pads = {k: p.GetPosition() for k, p in cu_pads(efp).items()}
    pairs = []
    for pin, num in pm["pinMap"][ref].items():
        k = pin[3:]
        if k in pads:
            i = int(k) - 1
            pairs.append((model_local(model[ref]["pads"][i]), (mm(pads[k].x), mm(pads[k].y))))
    best = None
    for deg in (0, 90, 180, 270):
        a = math.radians(deg)
        # KiCad: positive orientation = CCW on screen (y down): x' = x cos + y sin, y' = -x sin + y cos
        rot = [(lx * math.cos(a) + ly * math.sin(a), -lx * math.sin(a) + ly * math.cos(a)) for (lx, ly), _ in pairs]
        tx = sum(e[0] - r[0] for r, (_, e) in zip(rot, pairs)) / len(pairs)
        ty = sum(e[1] - r[1] for r, (_, e) in zip(rot, pairs)) / len(pairs)
        err = max(math.hypot(r[0] + tx - e[0], r[1] + ty - e[1]) for r, (_, e) in zip(rot, pairs))
        if best is None or err < best[0]:
            best = (err, deg, tx, ty)
    return best


placed = 0
for fp in board.GetFootprints():
    ref = fp.GetReference()
    if ref == "J20":
        fp.SetPosition(pcbnew.VECTOR2I(MM(cx), MM(cy)))
        fp.SetOrientationDegrees(0)
        continue
    efp = exp.FindFootprintByReference(ref)
    err, deg, tx, ty = fit(ref, efp)
    assert err < 0.01, (ref, err)
    fp.SetOrientationDegrees(deg)
    fp.SetPosition(pcbnew.VECTOR2I(MM(tx), MM(ty)))
    placed += 1
    # verify with the real pads (not the model): every non-custom pad must land
    # on its exported counterpart
    epads = {k: p.GetPosition() for k, p in cu_pads(efp).items()}
    real = {}
    for p in fp.Pads():
        real.setdefault(p.GetNumber(), []).append(p)
    for pin, num in pm["pinMap"][ref].items():
        i = int(pin[3:]) - 1
        if model[ref]["pads"][i]["shape"] == "custom":
            continue
        e = epads[pin[3:]]
        dmin = min(math.hypot(mm(p.GetPosition().x - e.x), mm(p.GetPosition().y - e.y)) for p in real[num])
        assert dmin < 0.005, (ref, num, dmin)

# J20 sanity: every real castellation centre lies on the outline, model land is 0.75 mm inward
j20 = board.FindFootprintByReference("J20")
ej20 = exp.FindFootprintByReference("J20")
epads = cu_pads(ej20)
for pin, num in pm["pinMap"]["J20"].items():
    pth = model["J20"]["pads"][int(pin[3:]) - 1]["pth"]
    want = pcbnew.PAD_ATTRIB_PTH if pth else pcbnew.PAD_ATTRIB_SMD
    rp = [p for p in j20.Pads() if p.GetNumber() == num and p.GetAttribute() == want]
    ep = epads[pin[3:]]
    d = min(math.hypot(mm(p.GetPosition().x - ep.GetPosition().x), mm(p.GetPosition().y - ep.GetPosition().y)) for p in rp)
    assert abs(d - (0.75 if pth else 0)) < 0.02, ("J20", num, d)

for d in edge:
    board.Add(d.Duplicate())

nets = {n.GetNetname(): n for n in board.GetNetsByNetcode().values()}


def real_net(item):
    name = item.GetNetname()
    if not name:
        return None
    return nets[net_of_id[name]]


ntrack = nvia = nzone = 0
if "--no-copper" not in flags:
    for t in exp.GetTracks():
        n = real_net(t)
        if t.Type() == pcbnew.PCB_VIA_T:
            v = pcbnew.PCB_VIA(board)
            v.SetPosition(t.GetPosition())
            v.SetWidth(t.GetWidth(pcbnew.F_Cu))
            v.SetDrill(t.GetDrill())
            v.SetViaType(pcbnew.VIATYPE_THROUGH)
            v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
            nvia += 1
        else:
            v = pcbnew.PCB_TRACK(board)
            v.SetStart(t.GetStart())
            v.SetEnd(t.GetEnd())
            v.SetWidth(t.GetWidth())
            v.SetLayer(t.GetLayer())
            ntrack += 1
        if n:
            v.SetNet(n)
        board.Add(v)
    if "--no-zones" not in flags:
        for z in exp.Zones():
            if z.GetIsRuleArea():
                continue  # tscircuit keepouts model the footprints' own rule areas
            nz = z.Duplicate(False).Cast()
            board.Add(nz)
            n = real_net(z)
            if n:
                nz.SetNet(n)
            nzone += 1
        if "--refill" in flags:
            pcbnew.ZONE_FILLER(board).Fill(board.Zones())

pcbnew.SaveBoard(out_path, board)
print(json.dumps({"placed": placed, "tracks": ntrack, "vias": nvia, "zones": nzone, "centre": [cx, cy]}))
