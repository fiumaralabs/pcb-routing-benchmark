# save one recording frame (read-only on the board): frames/NNNN.svg + frames/log.jsonl
import sys, os, json, time, glob, subprocess, pcbnew
W = "/benchmark/runs/claudemax-mcp-2"
board = sys.argv[1]; phase = sys.argv[2]; step = sys.argv[3]
extra = json.loads(sys.argv[4]) if len(sys.argv) > 4 else {}
fr = os.path.join(W, "frames"); n = len(glob.glob(os.path.join(fr, "[0-9]*.svg"))) + 1
svg = os.path.join(fr, "%04d.svg" % n)
subprocess.run(["/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli", "pcb", "export", "svg", "--layers",
    "F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Silkscreen,Edge.Cuts,F.Fab", "--mode-single", "--fit-page-to-board",
    "--exclude-drawing-sheet", "-o", svg, board], check=True, capture_output=True)
b = pcbnew.LoadBoard(board); MM = 1e6
placed = sum(1 for f in b.GetFootprints() if 83.5*MM <= f.GetPosition().x <= 116.5*MM and 84.5*MM <= f.GetPosition().y <= 115.5*MM)
vias = sum(1 for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T)
b.BuildConnectivity(); unrouted = b.GetConnectivity().GetUnconnectedCount(False)
rec = dict(frame=n, t=round(time.time() - float(open(os.path.join(W, ".start_epoch")).read()), 1), phase=phase, step=step,
           placed=placed, vias=vias, unrouted=unrouted, **extra)
open(os.path.join(fr, "log.jsonl"), "a").write(json.dumps(rec) + "\n"); print(json.dumps(rec))
