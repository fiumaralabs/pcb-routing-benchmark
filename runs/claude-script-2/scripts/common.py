import json, os, subprocess, time
import pcbnew

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "out", "c1.kicad_pcb")
FRAMES = os.path.join(ROOT, "frames")
CX, CY = 100.0, 100.0          # board centre (J20 origin)
W, H = 33.0, 31.0
T0 = float(open(os.path.join(ROOT, ".t0")).read())
LAYERS = "F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Silkscreen,Edge.Cuts,F.Fab"


def mm(v):
    return pcbnew.FromMM(v)


def P(x, y):
    """Board-relative mm -> absolute VECTOR2I."""
    return pcbnew.VECTOR2I(mm(CX + x), mm(CY + y))


def next_frame():
    os.makedirs(FRAMES, exist_ok=True)
    n = [int(f[:4]) for f in os.listdir(FRAMES) if f.endswith(".svg")]
    return max(n) + 1 if n else 1


def frame(board_path, phase, step, placed, vias, unrouted, **extra):
    n = next_frame()
    svg = os.path.join(FRAMES, f"{n:04d}.svg")
    subprocess.run(["kicad-cli", "pcb", "export", "svg", "--layers", LAYERS, "--mode-single",
                    "--fit-page-to-board", "--exclude-drawing-sheet", "-o", svg, board_path],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    rec = dict(frame=n, t=round(time.time() - T0, 1), phase=phase, step=step,
               placed=placed, vias=vias, unrouted=unrouted, **extra)
    with open(os.path.join(FRAMES, "log.jsonl"), "a") as f:
        f.write(json.dumps(rec) + "\n")
    return n
