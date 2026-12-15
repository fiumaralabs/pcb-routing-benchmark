"""Reconstruct a reveal of the tscircuit run as KiCad boards (one per frame).

tscircuit only returns the final layout, so frames replay it: J20 + outline first, parts in
the packer's order (most pads first, as tscircuit's largest_to_smallest), then tracks/vias in
the order tscircuit emitted them, then zones. Writes frames/NNNN.kicad_pcb + log.jsonl.
Usage: frames.py <final.kicad_pcb> <frames_dir> <events.json> <route_frames>
"""
import json
import os
import sys

import pcbnew

final_path, fdir, events_path, n_route = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
os.makedirs(fdir, exist_ok=True)
ev = json.load(open(events_path))
t_of = {e["ev"]: e["t"] / 1000 for e in ev}
t_pack0, t_pack1 = t_of.get("packing:start", 0.1), t_of.get("packing:end", 0.8)
t_r0, t_r1 = t_of.get("autorouting:start", t_pack1), t_of.get("autorouting:end", t_pack1 + 60)

src = pcbnew.LoadBoard(final_path)
fps = sorted(src.GetFootprints(), key=lambda f: (f.GetReference() != "J20", -len(f.Pads()), f.GetReference()))
tracks = list(src.GetTracks())
zones = list(src.Zones())
total_conn = 315
log = open(os.path.join(fdir, "log.jsonl"), "w")
frame = 0


def save(phase, step, placed, vias, unrouted, t, board):
    global frame
    frame += 1
    pcbnew.SaveBoard(os.path.join(fdir, f"{frame:04d}.kicad_pcb"), board)
    log.write(json.dumps(dict(frame=frame, t=round(t, 3), phase=phase, step=step, placed=placed,
                              vias=vias, unrouted=unrouted, reconstructed=True)) + "\n")


# each frame = the final board reloaded, minus what is not yet placed/routed (file order kept)
order = [f.GetReference() for f in fps]


def frame_board(n_placed, n_tracks, n_zones):
    b = pcbnew.LoadBoard(final_path)
    keep = set(order[:n_placed])
    for f in list(b.GetFootprints()):
        if f.GetReference() not in keep:
            b.Delete(f)
    for t in list(b.GetTracks())[n_tracks:]:
        b.Delete(t)
    for z in list(b.Zones())[n_zones:]:
        b.Delete(z)
    return b


for i in range(len(fps)):
    save("place", f"place {order[i]}", i + 1, 0, total_conn,
         t_pack0 + (t_pack1 - t_pack0) * i / max(1, len(fps) - 1), frame_board(i + 1, 0, 0))

per = max(1, -(-len(tracks) // n_route))
for k in range(per, len(tracks) + per, per):
    done = min(len(tracks), k)
    nv = sum(t.GetClass() == "PCB_VIA" for t in tracks[:done])
    save("route", f"tracks {done}/{len(tracks)}", len(fps), nv,
         round(total_conn * (1 - done / len(tracks))), t_r0 + (t_r1 - t_r0) * done / len(tracks),
         frame_board(len(fps), done, 0))

nv = sum(t.GetClass() == "PCB_VIA" for t in tracks)
for i in range(len(zones)):
    save("pour", f"zone {i + 1}/{len(zones)}", len(fps), nv, 0, t_r1 + 0.1 * (i + 1),
         frame_board(len(fps), len(tracks), i + 1))
log.close()
print("frames", frame)
