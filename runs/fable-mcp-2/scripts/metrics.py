# read-only: numbers for result.json (board stats, RF checks, decoupling distances, DRC summary)
import pcbnew, json, math, statistics, collections, os, time, sys
b = pcbnew.LoadBoard('out/c1.kicad_pcb'); mm = pcbnew.ToMM
RF = sorted(str(n) for n, ni in b.GetNetsByName().items() if 'RF50' in ni.GetNetClassName())
vias = [t for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T]; trk = [t for t in b.GetTracks() if t.Type() != pcbnew.PCB_VIA_T]
L = lambda ts: round(sum(mm(t.GetLength()) for t in ts), 2)
by_layer = collections.defaultdict(list)
for t in trk: by_layer[t.GetLayerName()].append(t)
rf = {n: {'vias': sum(v.GetNetname() == n for v in vias), 'length_mm': L([t for t in trk if t.GetNetname() == n]),
          'widths_mm': sorted({round(mm(t.GetWidth()), 3) for t in trk if t.GetNetname() == n}),
          'layers': sorted({t.GetLayerName() for t in trk if t.GetNetname() == n})} for n in RF}
# decoupling: every C with one GND pad and one power pad -> distance to the nearest U pad on that power net
pos = lambda p: (mm(p.GetPosition().x), mm(p.GetPosition().y))
upads = collections.defaultdict(list)
for f in b.GetFootprints():
    if f.GetReference().startswith('U'):
        for p in f.Pads(): upads[p.GetNetname()].append((pos(p), f.GetReference() + '.' + p.GetNumber()))
dec = {}
for f in b.GetFootprints():
    r = f.GetReference(); nets = {p.GetNetname(): p for p in f.Pads()}
    if r.startswith('C') and 'GND' in nets and len(nets) == 2:
        n = next(k for k in nets if k != 'GND')
        if upads.get(n): d, pin = min((math.dist(pos(nets[n]), q), name) for q, name in upads[n]); dec[r] = (round(d, 2), pin, n)
d = json.load(open('drc.json')); sev = collections.Counter(v['severity'] for v in d['violations'])
start = int(open('.start_time').read())
bb = b.GetBoardEdgesBoundingBox()
EW = max(mm(g.GetWidth()) for g in b.GetDrawings() if g.GetLayerName() == 'Edge.Cuts')  # ponytail: bbox includes the edge line width
res = {
    'contestant': 'fable-mcp-2', 'tool': 'KiCad MCP server (mixelpixx KiCAD-MCP-Server) + its Freerouting autoroute',
    'unconnected': len(d['unconnected_items']), 'drc_errors': sev.get('error', 0), 'drc_warnings': sev.get('warning', 0),
    'drc_warning_types': dict(collections.Counter(v['type'] for v in d['violations'])), 'schematic_parity': len(d.get('schematic_parity', [])),
    'board_mm': [round(mm(bb.GetWidth()) - EW, 2), round(mm(bb.GetHeight()) - EW, 2)], 'board_area_mm2': round((mm(bb.GetWidth()) - EW) * (mm(bb.GetHeight()) - EW), 1),
    'footprints': len(b.GetFootprints()), 'footprints_on_bottom': sum(f.IsFlipped() for f in b.GetFootprints()),
    'vias': len(vias), 'vias_gnd': sum(v.GetNetname() == 'GND' for v in vias), 'track_segments': len(trk), 'track_length_mm': L(trk),
    'track_length_by_layer_mm': {k: L(v) for k, v in sorted(by_layer.items())},
    'zones': [','.join(b.GetLayerName(l) for l in z.GetLayerSet().Seq()) + ' ' + z.GetNetname() for z in b.Zones() if not z.GetIsRuleArea()],
    'rf': rf, 'decoupling_median_mm': round(statistics.median(v[0] for v in dec.values()), 2), 'decoupling_max_mm': max(v[0] for v in dec.values()),
    'decoupling_caps': len(dec), 'decoupling': dec,
    'frames': len([f for f in os.listdir('frames') if f.endswith('.svg')]), 'frames_reconstructed': sum('reconstructed' in l for l in open('frames/log.jsonl')),
    'wall_clock_min': round((time.time() - start) / 60, 1), 'heypcb_cost_usd': 0, 'cost_note': 'no paid service used (local Freerouting)',
}
json.dump(res, open('result.json', 'w'), indent=1)
print(json.dumps({k: v for k, v in res.items() if k != 'decoupling'}, indent=1))
print(sorted(dec.items(), key=lambda kv: -kv[1][0])[:8])
