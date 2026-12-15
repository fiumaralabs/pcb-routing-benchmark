# reconstructed reveal of the autoroute result (the tool returns only the final board):
# final board minus net chunks, nets ordered left to right; works on a temp copy, never on out/c1.kicad_pcb
import sys, os, json, subprocess, pcbnew
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
K = int(sys.argv[1]) if len(sys.argv) > 1 else 30
sig = lambda t: (t.Type(), t.GetLayer(), t.GetStart().x, t.GetStart().y, t.GetEnd().x, t.GetEnd().y)
pre, fin, tmp = W + '/logs/pre_autoroute.kicad_pcb', W + '/out/c1.kicad_pcb', W + '/logs/frame_tmp.kicad_pcb'
old = {sig(t) for t in pcbnew.LoadBoard(pre).GetTracks()}
b = pcbnew.LoadBoard(fin)
new = [t for t in b.GetTracks() if sig(t) not in old]
minx = {}
for t in new: minx[t.GetNetname()] = min(minx.get(t.GetNetname(), 1e18), t.GetStart().x)
nets = sorted(minx, key=minx.get)
chunk = {n: i * K // len(nets) for i, n in enumerate(nets)}
state = W + '/logs/frames_seen.json'; seen = json.load(open(state)); n0 = seen['n']
start = int(open(W + '/.start_time').read()); t0, t1 = os.path.getmtime(pre) - start, os.path.getmtime(fin) - start
mm = pcbnew.ToMM; recs = []
for j in range(K - 1, 0, -1):          # frame j shows chunks < j routed
    for t in [t for t in new if chunk[t.GetNetname()] == j]: b.Remove(t)
    pcbnew.SaveBoard(tmp, b)
    subprocess.run(['kicad-cli', 'pcb', 'export', 'svg', '--layers', 'F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Silkscreen,Edge.Cuts,F.Fab',
                    '--mode-single', '--fit-page-to-board', '--exclude-drawing-sheet', '-o', f'{W}/frames/{n0 + j:04d}.svg', tmp],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    b.BuildConnectivity()
    recs.append({"frame": n0 + j, "t": int(t0 + (t1 - t0) * j / K), "phase": "route", "step": "autoroute-freerouting", "placed": 78,
                 "vias": sum(1 for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T),
                 "unrouted": b.GetConnectivity().GetUnconnectedCount(True), "reconstructed": True})
open(W + '/frames/log.jsonl', 'a').write(''.join(json.dumps(r) + '\n' for r in reversed(recs)))
seen['n'] = n0 + K - 1; json.dump(seen, open(state, 'w'))
print('frames:', seen['n'], 'autorouted items', len(new), 'nets', len(nets))
