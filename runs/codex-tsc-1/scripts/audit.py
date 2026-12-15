import json, re, statistics, collections
from pathlib import Path
import pcbnew as p

tokens = iter(re.findall(r'"(?:\\.|[^"\\])*"|[()]|[^\s()]+', Path('hardware/c1/c1.net').read_text()))
def parse():
    result = []
    for token in tokens:
        if token == ')': return result
        result.append(parse() if token == '(' else json.loads(token) if token.startswith('"') else token)
    return result
root = parse()[0]
def child(node, key):
    return next((v for v in node if isinstance(v, list) and v and v[0] == key), [])
def value(node, key):
    item = child(node, key)
    return item[1] if len(item) > 1 else ''
comps = {value(c, 'ref'): c for c in child(root, 'components')[1:]}
sheets = {ref: value(child(c, 'sheetpath'), 'names') for ref, c in comps.items()}
b = p.LoadBoard('out/c1.kicad_pcb')
fps = {f.GetReference(): f for f in b.GetFootprints()}
distances = []
for net in child(root, 'nets')[1:]:
    name = value(net, 'name')
    if name == 'GND': continue
    nodes = [n for n in net if isinstance(n, list) and n[0] == 'node']
    powers = [n for n in nodes if value(n, 'ref').startswith('U') and value(n, 'pintype').startswith('power_') and 'no_connect' not in value(n, 'pintype')]
    caps = [n for n in nodes if value(n, 'ref').startswith('C')]
    for cap in caps:
        ref = value(cap, 'ref')
        candidates = [n for n in powers if sheets[value(n, 'ref')] == sheets[ref]]
        if not candidates: continue
        pad = next(q for q in fps[ref].Pads() if q.GetNumber() == value(cap, 'pin'))
        options = [(n, q) for n in candidates for q in fps[value(n, 'ref')].Pads() if q.GetNumber() == value(n, 'pin')]
        n, q = min(options, key=lambda item: (pad.GetPosition() - item[1].GetPosition()).EuclideanNorm())
        distances.append({'reference': ref, 'net': name, 'sheet': sheets[ref], 'ic': value(n, 'ref'), 'pin': value(n, 'pin'), 'pin_function': value(n, 'pinfunction'), 'distance_mm': round(p.ToMM((pad.GetPosition() - q.GetPosition()).EuclideanNorm()), 4)})
power_tracks = {}
for name in ['VIN', 'VDD_HOST_1V8']:
    tracks = [t for t in b.GetTracks() if not isinstance(t, p.PCB_VIA) and t.GetNetname() == name]
    widths = collections.defaultdict(float)
    for t in tracks: widths[round(p.ToMM(t.GetWidth()), 6)] += p.ToMM(t.GetLength())
    power_tracks[name] = {str(w): round(length, 4) for w, length in sorted(widths.items())}
print(json.dumps({'decoupling_same_sheet_power_pins': {'definition': 'Pad-center distance to nearest IC pin typed power_in or power_out on the same net and schematic sheet. Includes DNP and supply bulk capacitors; no claim of unique intended IC ownership.', 'median_mm': round(statistics.median(d['distance_mm'] for d in distances), 4), 'capacitors': sorted(distances, key=lambda d: d['reference'])}, 'power_track_length_by_width_mm': power_tracks}, indent=2))
