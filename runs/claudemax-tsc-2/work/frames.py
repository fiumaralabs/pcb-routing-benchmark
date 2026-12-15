"""Reconstructed reveal frames from the final board (tscircuit only returns the
final result). Placement: parts appear in PackSolver2's real order (pad count
desc, ties in circuit order). Routing: tracks/vias appear net by net in the
autorouter's output order. Pour: zones last.
usage: frames.py final.kicad_pcb order.json outdir n_route_frames t_place t_route
writes outdir/boards/NNNN.kicad_pcb + plan.jsonl; svg export is done by frames.sh"""
import json, os, sys
import pcbnew

src, order_path, outdir, n_route, t_place, t_route = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6])
info = json.load(open(order_path))
place_order = info["place_order"]          # refs, J20 first
net_order = info["net_order"]              # KiCad net names in router output order
os.makedirs(f"{outdir}/boards", exist_ok=True)

base = pcbnew.LoadBoard(src)
tracks = list(base.GetTracks())
rank = {n: i for i, n in enumerate(net_order)}
tracks.sort(key=lambda t: (rank.get(t.GetNetname(), len(rank)), t.Type() == pcbnew.PCB_VIA_T))
chunks = [tracks[round(i * len(tracks) / n_route):round((i + 1) * len(tracks) / n_route)] for i in range(n_route)]

frames = []
for k in range(1, len(place_order) + 1):
    frames.append(("place", k, set(place_order[:k]), 0, False))
for k in range(1, n_route + 1):
    frames.append(("route", k, set(place_order), sum(len(c) for c in chunks[:k]), False))
frames.append(("pour", 1, set(place_order), len(tracks), True))

plan = open(f"{outdir}/plan.jsonl", "w")
for i, (phase, step, refs, ntr, zones) in enumerate(frames):
    b = pcbnew.LoadBoard(src)
    keep = {(t.GetStart().x, t.GetStart().y, t.GetEnd().x, t.GetEnd().y, t.GetLayer(), t.Type()) for t in tracks[:ntr]}
    drop_tracks = [t for t in b.GetTracks() if (t.GetStart().x, t.GetStart().y, t.GetEnd().x, t.GetEnd().y, t.GetLayer(), t.Type()) not in keep]
    drop_zones = [] if zones else list(b.Zones())
    drop_fps = [fp for fp in b.GetFootprints() if fp.GetReference() not in refs]
    for t in drop_tracks:
        b.Delete(t)
    for z in drop_zones:
        b.Delete(z)
    for fp in drop_fps:
        b.Delete(fp)
    b.BuildConnectivity()
    unrouted = b.GetConnectivity().GetUnconnectedCount(False) if phase != "place" else None
    vias = sum(1 for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T)
    pcbnew.SaveBoard(f"{outdir}/boards/{i:04d}.kicad_pcb", b)
    t = (t_place * step / len(place_order) if phase == "place" else
         t_place + t_route * step / n_route if phase == "route" else t_place + t_route + 1)
    plan.write(json.dumps({"frame": i, "t": round(t, 2), "phase": phase, "step": step, "placed": len(refs),
                           "vias": vias, "unrouted": unrouted, "reconstructed": True}) + "\n")
    plan.flush()
print(len(frames))
