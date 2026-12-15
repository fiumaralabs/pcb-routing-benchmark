# read-only: one frames/log.jsonl line for a board
import sys, json, time, pcbnew
brd, frame, phase, step = sys.argv[1:5]
b = pcbnew.LoadBoard(brd)
mm = pcbnew.ToMM
placed = sum(1 for f in b.GetFootprints() if 83.5 <= mm(f.GetPosition().x) <= 116.5 and 84.5 <= mm(f.GetPosition().y) <= 115.5)
vias = sum(1 for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T)
b.BuildConnectivity()
d = {"frame": frame, "t": int(time.time()) - int(open(brd.rsplit("/", 2)[0] + "/.start_time").read().strip() if "/tmp" not in brd else open("/benchmark/runs/fable-mcp-1/.start_time").read().strip()),
     "phase": phase, "step": step, "placed": placed, "vias": vias,
     "unrouted": b.GetConnectivity().GetUnconnectedCount(True)}
if len(sys.argv) > 5 and sys.argv[5] == "reconstructed":
    d["reconstructed"] = True
print(json.dumps(d))
