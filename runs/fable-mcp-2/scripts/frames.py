# harvest MCP backups + current board, export one frame per new board state, append frames/log.jsonl
import sys, os, glob, shutil, hashlib, json, subprocess, pcbnew
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
phase, step = sys.argv[1], sys.argv[2]
os.makedirs(W + '/frames', exist_ok=True)
state = W + '/logs/frames_seen.json'
seen = json.load(open(state)) if os.path.exists(state) else {"hashes": [], "n": 0}
start = int(open(W + '/.start_time').read())
cands = sorted(glob.glob(W + '/out/.mcp-backups/c1.kicad_pcb.*'), key=os.path.getmtime) + [W + '/out/c1.kicad_pcb']
tmp = W + '/logs/frame_tmp.kicad_pcb'
for c in cands:
    h = hashlib.md5(open(c, 'rb').read()).hexdigest()
    if h in seen['hashes']:
        continue
    seen['hashes'].append(h); seen['n'] += 1; n = seen['n']
    shutil.copy2(c, tmp)
    subprocess.run(['kicad-cli', 'pcb', 'export', 'svg', '--layers', 'F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Silkscreen,Edge.Cuts,F.Fab',
                    '--mode-single', '--fit-page-to-board', '--exclude-drawing-sheet', '-o', f'{W}/frames/{n:04d}.svg', tmp],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    b = pcbnew.LoadBoard(tmp); b.BuildConnectivity()
    mm = pcbnew.ToMM
    placed = sum(1 for f in b.GetFootprints() if 83.5 <= mm(f.GetPosition().x) <= 116.5 and 84.5 <= mm(f.GetPosition().y) <= 115.5)
    vias = sum(1 for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T)
    rec = {"frame": n, "t": int(os.path.getmtime(c)) - start, "phase": phase, "step": step, "placed": placed, "vias": vias,
           "unrouted": b.GetConnectivity().GetUnconnectedCount(True)}
    if len(sys.argv) > 3:
        rec["reconstructed"] = True
    open(W + '/frames/log.jsonl', 'a').write(json.dumps(rec) + '\n')
    json.dump(seen, open(state, 'w'))
print('frames:', seen['n'])
