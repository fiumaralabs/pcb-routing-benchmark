import pcbnew, json, os, time, subprocess
MM = pcbnew.FromMM
OX, OY = 150.0, 100.0   # board centre in KiCad coordinates
WD = '/benchmark/runs/claudemax-script-2'
T0 = float(open(WD + '/.t0').read())

def P(x, y):
    return pcbnew.VECTOR2I(MM(float(OX + x)), MM(float(OY + y)))

def rel(v):
    return (pcbnew.ToMM(v.x) - OX, pcbnew.ToMM(v.y) - OY)

_frame = [len([f for f in os.listdir(WD + '/frames_src') if f.endswith('.kicad_pcb')])]

def snap(board, phase, step, **kw):
    """Save an intermediate board for the frame reel; SVGs are exported in batch later."""
    n = _frame[0]
    path = f'{WD}/frames_src/{n:04d}.kicad_pcb'
    pcbnew.SaveBoard(path, board)
    vias = sum(1 for t in board.GetTracks() if t.Type() == pcbnew.PCB_VIA_T)
    if kw.get('unrouted') is None:
        board.BuildConnectivity()
        kw['unrouted'] = board.GetConnectivity().GetUnconnectedCount(False)
    rec = dict(frame=n, t=round(time.time() - T0, 1), phase=phase, step=step, vias=vias, **kw)
    with open(WD + '/frames_src/log.jsonl', 'a') as f:
        f.write(json.dumps(rec) + '\n')
    _frame[0] += 1
