# read-only: turn snaps/*.kicad_pcb (+ current board as last state) into frames/NNNN.svg + log.jsonl
# each backup is the board BEFORE a save, so state k = backup k+1; last state = current board
import sys, os, json, time, glob, subprocess, hashlib, datetime, pcbnew
W = "/benchmark/runs/fable-mcp-1"
T0 = int(open(W + "/.start_time").read().strip())
LAYERS = "F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Silkscreen,Edge.Cuts,F.Fab"
mm = pcbnew.ToMM
done = json.load(open(W + "/snaps/done.json")) if os.path.exists(W + "/snaps/done.json") else {"hashes": [], "prev": None}

def state(path):
    b = pcbnew.LoadBoard(path)
    fps = {f.GetReference(): (f.GetPosition().x, f.GetPosition().y, f.GetOrientationDegrees()) for f in b.GetFootprints()}
    placed = sum(1 for x, y, _ in fps.values() if 83.5 <= mm(x) <= 116.5 and 84.5 <= mm(y) <= 115.5)
    trk = [t for t in b.GetTracks()]
    vias = sum(1 for t in trk if t.Type() == pcbnew.PCB_VIA_T)
    nets = {}
    for t in trk:
        nets[t.GetNetname()] = nets.get(t.GetNetname(), 0) + 1
    zones = [(z.GetNetname(), b.GetLayerName(z.GetFirstLayer()), z.IsFilled()) for z in b.Zones()]
    edge = sum(1 for d in b.GetDrawings() if d.GetLayer() == pcbnew.Edge_Cuts)
    b.BuildConnectivity()
    return {"fps": fps, "placed": placed, "vias": vias, "segs": len(trk) - vias, "nets": nets, "zones": zones,
            "edge": edge, "unrouted": b.GetConnectivity().GetUnconnectedCount(True)}

def describe(p, s):
    if p is None:
        return "place", "start"
    moved = sorted(r for r in s["fps"] if tuple(p["fps"].get(r, ())) != tuple(s["fps"][r]))
    if moved:
        return "place", "placed " + ",".join(moved)
    if len(s["zones"]) != len(p["zones"]) or s["zones"] != p["zones"]:
        new = [z for z in s["zones"] if z not in p["zones"]]
        return "pour", "zones: " + "; ".join(f"{n} on {l}{' (filled)' if f else ''}" for n, l, f in new[:4])
    if s["edge"] != p["edge"]:
        return "place", "board outline 33x31 mm on Edge.Cuts"
    ch = sorted(n.split("/")[-1] or "GND" for n in s["nets"] if s["nets"][n] != p["nets"].get(n, 0))
    gone = sorted(n.split("/")[-1] for n in p["nets"] if n not in s["nets"])
    if ch or gone:
        d = (s["segs"] - p["segs"], s["vias"] - p["vias"])
        return "route", f"{d[0]:+d} segments {d[1]:+d} vias: " + ",".join((ch + gone)[:6]) + ("..." if len(ch + gone) > 6 else "")
    return None, None

snaps = sorted(glob.glob(W + "/snaps/2*.kicad_pcb")) + [W + "/out/c1.kicad_pcb"]
prev = done["prev"]
n = len([f for f in os.listdir(W + "/frames") if f.endswith(".svg")])
for path in snaps:
    h = hashlib.sha1(open(path, "rb").read()).hexdigest()
    if h in done["hashes"]:
        continue
    s = state(path)
    phase, step = describe(prev, s)
    done["hashes"].append(h)
    if phase is None:
        continue
    n += 1
    name = os.path.basename(path)
    if name[0] == "2":  # backup taken just before the NEXT save: use its timestamp as an upper bound
        t = int(datetime.datetime.strptime(name[:15], "%Y%m%d-%H%M%S").timestamp()) - T0
    else:
        t = int(time.time()) - T0
    subprocess.run(["kicad-cli", "pcb", "export", "svg", "--layers", LAYERS, "--mode-single", "--fit-page-to-board",
                    "--exclude-drawing-sheet", "-o", f"{W}/frames/{n:04d}.svg", path], capture_output=True)
    line = {"frame": f"{n:04d}", "t": t, "phase": phase, "step": step, "placed": s["placed"], "vias": s["vias"], "unrouted": s["unrouted"]}
    open(W + "/frames/log.jsonl", "a").write(json.dumps(line) + "\n")
    print(line)
    prev = {k: (v if k != "fps" else {r: list(x) for r, x in v.items()}) for k, v in s.items()}
done["prev"] = prev
json.dump(done, open(W + "/snaps/done.json", "w"))
