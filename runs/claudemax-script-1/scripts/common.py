import pcbnew, json, os, subprocess, time
WD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OX, OY = 100.0, 100.0          # board centre (J20 origin)
BW, BH = 33.0, 31.0
KCLI = "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"
T0 = float(open(os.path.join(WD, 'start_time.txt')).read())
mm = pcbnew.FromMM
def P(x, y): return pcbnew.VECTOR2I(mm(OX + x), mm(OY + y))

def strip_fills(path):
    t = open(path).read()
    out, i = [], 0
    while True:
        j = t.find("(filled_polygon", i)
        if j < 0: break
        out.append(t[i:j]); d = 0
        for k in range(j, len(t)):
            if t[k] == "(": d += 1
            elif t[k] == ")":
                d -= 1
                if d == 0: break
        i = k + 1
    out.append(t[i:])
    open(path, "w").write("".join(out))

def frame(board, phase, step, reconstructed=False):
    """Save board snapshot -> frames/NNNN.svg + log.jsonl line."""
    fdir = os.path.join(WD, "frames")
    os.makedirs(fdir, exist_ok=True)
    n = len([f for f in os.listdir(fdir) if f.endswith(".svg")])
    tmp = os.path.join(WD, "frames", "_snap.kicad_pcb")
    save(board, tmp)
    if phase != "pour":   # organiser's layer order draws In4/B.Cu last: strip fills from the
        strip_fills(tmp)  # snapshot only, so place/route frames keep the copper visible
    svg = os.path.join(fdir, "%04d.svg" % n)
    subprocess.run([KCLI, "pcb", "export", "svg", "--layers",
                    "F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Silkscreen,Edge.Cuts,F.Fab",
                    "--mode-single", "--fit-page-to-board", "--exclude-drawing-sheet",
                    "-o", svg, tmp], capture_output=True)
    placed = sum(1 for fp in board.GetFootprints()
                 if abs(pcbnew.ToMM(fp.GetPosition().x) - OX) < BW/2 and abs(pcbnew.ToMM(fp.GetPosition().y) - OY) < BH/2)
    vias = sum(1 for t in board.GetTracks() if t.Type() == pcbnew.PCB_VIA_T)
    board.BuildConnectivity()
    unrouted = board.GetConnectivity().GetUnconnectedCount(True)
    rec = {"frame": n, "t": round(time.time() - T0, 1), "phase": phase, "step": step,
           "placed": placed, "vias": vias, "unrouted": unrouted}
    if reconstructed: rec["reconstructed"] = True
    with open(os.path.join(fdir, "log.jsonl"), "a") as f:
        f.write(json.dumps(rec) + "\n")
    return n

import shutil
PRO = os.path.join(WD, "hardware", "c1", "c1.kicad_pro")
def load(path):
    """Load a board with the contest project (net classes/rules) beside it."""
    shutil.copy(PRO, os.path.splitext(path)[0] + ".kicad_pro")
    return pcbnew.LoadBoard(path)
def save(board, path):
    """SaveBoard also writes <name>.kicad_pro; put the pristine project back."""
    board.Save(path)
    shutil.copy(PRO, os.path.splitext(path)[0] + ".kicad_pro")
