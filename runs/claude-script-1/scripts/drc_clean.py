"""Run DRC; delete stitching vias (from out/stitch.json) involved in any violation or dangling."""
import sys, json, subprocess; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *
stitch = {(round(x, 3), round(y, 3)) for x, y in json.load(open(W + '/out/stitch.json'))}
for it in range(4):
    subprocess.run(['kicad-cli', 'pcb', 'drc', '--severity-all', '--format', 'json', '-o', '/tmp/dc.json', PCB], capture_output=True)
    d = json.load(open('/tmp/dc.json'))
    bad = {i['uuid'] for v in d['violations'] if v['type'] not in ('silk_over_copper', 'silk_overlap') for i in v['items']}
    b = pcbnew.LoadBoard(PCB)
    rm = [t for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T and t.m_Uuid.AsString() in bad
          and tuple(round(v, 3) for v in rel(t.GetPosition())) in stitch]
    print('iter', it, 'violations', len(d['violations']), 'removing', len(rm))
    if not rm: break
    for v in rm: b.Remove(v)
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    pcbnew.SaveBoard(PCB, b)
