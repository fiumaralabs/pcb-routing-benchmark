# Rebuild frames/ in chronological order: existing frames + every MCP backup board (real intermediate
# states) + a reconstructed reveal of the autorouter pass (marked "reconstructed": true).
# Read-only on the deliverable: temp boards are written to /tmp only.
import os, sys, json, glob, shutil, subprocess, datetime
import pcbnew
RUN = '/benchmark/runs/claudemax-mcp-1'
FR, NEW = RUN + '/work/frames_old', RUN + '/frames_new'
SNAP = RUN + '/work/allsnap'
FINAL = RUN + '/out/c1.kicad_pcb'
T0 = float(open('/tmp/claudemax-mcp-1-start').read())
LAYERS = 'F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Silkscreen,Edge.Cuts,F.Fab'
old = {r['frame']: r for r in (json.loads(l) for l in open(FR + '/log.jsonl'))}

def snap_t(name):
    d = datetime.datetime.strptime(name[:15], '%Y%m%d-%H%M%S')
    return d.timestamp() - T0

def stats(path):
    b = pcbnew.LoadBoard(path)
    placed = sum(1 for f in b.GetFootprints() if 83.4 <= pcbnew.ToMM(f.GetPosition().x) <= 116.6 and 84.4 <= pcbnew.ToMM(f.GetPosition().y) <= 115.6)
    vias = sum(1 for t in b.GetTracks() if t.GetClass() == 'PCB_VIA')
    b.BuildConnectivity()
    return placed, vias, b.GetConnectivity().GetUnconnectedCount(False)

items = []   # (kind, src, rec)
for k in range(0, 31):                       # placement + RF frame
    items.append(('svg', f'{FR}/{k:04d}.svg', old[k]))
snaps = sorted(os.listdir(SNAP))
def add_snaps(lo, hi, phase, step):
    for s in snaps:
        if lo <= s[:15] < hi:
            items.append(('board', f'{SNAP}/{s}', dict(phase=phase, step=step, t=round(snap_t(s), 1))))
add_snaps('20261214-112500', '20261214-112600', 'route', 'power fan-out step (MCP backup)')
items.append(('svg', f'{FR}/0031.svg', old[31]))
items.append(('reveal', None, dict(phase='route', step='Freerouting pass (reconstructed reveal)', reconstructed=True)))
for k in (32, 33):
    items.append(('svg', f'{FR}/{k:04d}.svg', old[k]))
add_snaps('20261214-114400', '20261214-114500', 'route', 'escape vias / GND stitching (MCP backup)')
items.append(('svg', f'{FR}/0034.svg', old[34]))
add_snaps('20261214-115300', '20261214-115500', 'route', 'via repairs (MCP backup)')
for k in range(35, 40):
    items.append(('svg', f'{FR}/{k:04d}.svg', old[k]))
add_snaps('20261214-121600', '20261214-122300', 'route', 'via-in-pad removal + GNSS/RESET re-route (MCP backup)')
items.append(('board', FINAL, dict(phase='pour', step='final: zones filled, DRC 0/0/0, no via-in-pad', t=round(os.path.getmtime(FINAL) - T0, 1))))

os.makedirs(NEW, exist_ok=True)
log = open(NEW + '/log.jsonl', 'w')
n = 0
def export(src_board, rec):
    global n
    out = f'{NEW}/{n:04d}.svg'
    subprocess.run(['kicad-cli', 'pcb', 'export', 'svg', '--layers', LAYERS, '--mode-single', '--fit-page-to-board',
                    '--exclude-drawing-sheet', '-o', out, src_board], check=True, capture_output=True)
    p, v, u = stats(src_board)
    r = dict(frame=n, t=rec.get('t'), phase=rec['phase'], step=rec['step'], placed=p, vias=v, unrouted=u)
    if rec.get('reconstructed'): r['reconstructed'] = True
    log.write(json.dumps(r) + '\n'); n += 1

for kind, src, rec in items:
    if kind == 'svg':
        shutil.copy(src, f'{NEW}/{n:04d}.svg')
        r = dict(rec); r['frame'] = n
        log.write(json.dumps(r) + '\n'); n += 1
    elif kind == 'board':
        tmp = '/tmp/rf_frame.kicad_pcb'; shutil.copy(src, tmp)
        export(tmp, rec)
    else:
        # reveal: final routing minus everything not present after the manual fan-out, added back net by net
        start_ids = set()
        bs = pcbnew.LoadBoard(f'{SNAP}/' + [s for s in snaps if s[:15] < '20261214-112600'][-1])
        for t in bs.GetTracks(): start_ids.add(t.m_Uuid.AsString())
        fb = pcbnew.LoadBoard(FINAL)
        rest = [t for t in fb.GetTracks() if t.m_Uuid.AsString() not in start_ids]
        rest.sort(key=lambda t: (t.GetNetname() == 'GND', t.GetNetname(), pcbnew.ToMM(t.GetPosition().x)))
        t_a, t_b = old[31]['t'], old[32]['t']
        STEPS = 80
        for z in fb.Zones(): z.UnFill()
        for t in rest: fb.Remove(t)
        chunks = [rest[i * len(rest) // STEPS:(i + 1) * len(rest) // STEPS] for i in range(STEPS)]
        for i, ch in enumerate(chunks):
            for t in ch: fb.Add(t)
            tmp = '/tmp/rf_reveal.kicad_pcb'
            pcbnew.SaveBoard(tmp, fb)
            r = dict(rec); r['t'] = round(t_a + (t_b - t_a) * (i + 1) / STEPS, 1)
            export(tmp, r)
log.close()
print('frames', n)
