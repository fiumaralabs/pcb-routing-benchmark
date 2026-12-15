# Save one frame: SVG export of the saved board + log.jsonl line. Read-only on the board.
import sys, os, json, time, subprocess, glob
import pcbnew
RUN = '/benchmark/runs/claudemax-mcp-1'
BOARD = os.environ.get('FRAME_BOARD', RUN + '/out/c1.kicad_pcb')
FR = RUN + '/frames'
phase, step = sys.argv[1], sys.argv[2]
extra = json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}
n = len(glob.glob(FR + '/[0-9][0-9][0-9][0-9].svg'))
out = f'{FR}/{n:04d}.svg'
subprocess.run(['kicad-cli', 'pcb', 'export', 'svg', '--layers',
                'F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Silkscreen,Edge.Cuts,F.Fab',
                '--mode-single', '--fit-page-to-board', '--exclude-drawing-sheet', '-o', out, BOARD],
               check=True, capture_output=True)
b = pcbnew.LoadBoard(BOARD)
placed = sum(1 for f in b.GetFootprints() if 83.4 <= pcbnew.ToMM(f.GetPosition().x) <= 116.6 and 84.4 <= pcbnew.ToMM(f.GetPosition().y) <= 115.6)
vias = sum(1 for t in b.GetTracks() if t.GetClass() == 'PCB_VIA')
b.BuildConnectivity()
unrouted = b.GetConnectivity().GetUnconnectedCount(False)
t0 = float(open('/tmp/claudemax-mcp-1-start').read())
rec = dict(frame=n, t=round(time.time() - t0, 1), phase=phase, step=step, placed=placed, vias=vias, unrouted=unrouted)
rec.update(extra)
open(FR + '/log.jsonl', 'a').write(json.dumps(rec) + '\n')
print(json.dumps(rec))
