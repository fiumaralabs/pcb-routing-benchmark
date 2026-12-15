import os, json, time, subprocess, pcbnew
W = '/benchmark/runs/claude-script-1'
PCB = W + '/out/c1.kicad_pcb'
OX, OY = 100.0, 100.0
T0 = float(open(W + '/start_time').read())
def mm(v): return pcbnew.FromMM(v)
def P(x, y): return pcbnew.VECTOR2I(mm(OX + x), mm(OY + y))
def rel(v): return (pcbnew.ToMM(v.x) - OX, pcbnew.ToMM(v.y) - OY)
def frame(board, phase, step, path=None, **kw):
    path = path or PCB
    """Save board, export an SVG frame and log a line."""
    pcbnew.SaveBoard(path, board)
    os.makedirs(W + '/frames', exist_ok=True)
    log = W + '/frames/log.jsonl'
    n = sum(1 for _ in open(log)) if os.path.exists(log) else 0
    subprocess.run(['kicad-cli', 'pcb', 'export', 'svg', '--layers',
                    'F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Silkscreen,Edge.Cuts,F.Fab',
                    '--mode-single', '--fit-page-to-board', '--exclude-drawing-sheet',
                    '-o', f'{W}/frames/{n:04d}.svg', path], capture_output=True)
    tracks = [t for t in board.GetTracks()]
    vias = sum(1 for t in tracks if t.Type() == pcbnew.PCB_VIA_T)
    board.BuildConnectivity()
    unrouted = board.GetConnectivity().GetUnconnectedCount(False)
    placed = sum(1 for f in board.GetFootprints() if abs(rel(f.GetPosition())[0]) < 20)
    rec = dict(frame=n, t=round(time.time() - T0, 1), phase=phase, step=step,
               placed=placed, vias=vias, unrouted=unrouted, **kw)
    open(log, 'a').write(json.dumps(rec) + '\n')
    return rec
