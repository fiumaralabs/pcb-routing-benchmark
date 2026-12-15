# Score a packed (unrouted) circuit JSON: overlaps/keep-in via keepin.py logic, RF MST length,
# decoupling (cap non-GND pad -> nearest IC pad on same net), total ratsnest MST length.
import json, sys, math, collections, subprocess
cj = json.load(open(sys.argv[1])); nmj = json.load(open(sys.argv[1].replace('.json', '.netmap.json')))
src = {e['source_component_id']: e['name'] for e in cj if e['type'] == 'source_component'}
comp = {e['pcb_component_id']: src[e['source_component_id']] for e in cj if e['type'] == 'pcb_component'}
netof = {(r, p['port']): p['net'] for r, ps in nmj['portsByRef'].items() for p in ps}
pads = collections.defaultdict(list)
for e in cj:
    if e['type'] in ('pcb_smtpad', 'pcb_plated_hole') and e.get('pcb_component_id') in comp:
        r = comp[e['pcb_component_id']]
        hint = [h for h in e.get('port_hints', []) if h.startswith('pin')]
        if not hint: continue
        n = netof.get((r, hint[0]))
        if not n: continue
        if 'x' in e: x, y = e['x'], e['y']
        else:
            xs = [p['x'] for p in e['points']]; ys = [p['y'] for p in e['points']]; x, y = sum(xs)/len(xs), sum(ys)/len(ys)
        pads[n].append((r, x, y))
def mst(pts):
    if len(pts) < 2: return 0
    inn = [False]*len(pts); d = [math.inf]*len(pts); d[0] = 0; tot = 0
    for _ in pts:
        i = min((k for k in range(len(pts)) if not inn[k]), key=lambda k: d[k]); inn[i] = True; tot += d[i]
        for k in range(len(pts)):
            if not inn[k]: d[k] = min(d[k], math.hypot(pts[i][1]-pts[k][1], pts[i][2]-pts[k][2]))
    return tot
RF = ["/Modem and SIM/LTE_ANT", "/GNSS/GNSS_ANT", "/Host and flash/HOST_RF", "/Host and flash/RF_MATCH1", "/Host and flash/RF_MATCH2", "/Host and flash/BLE_UFL"]
rf = {n.split('/')[-1]: round(mst(pads[n]), 1) for n in RF}
tot = sum(mst(v) for n, v in pads.items() if n != 'GND')
dec = []
byref = collections.defaultdict(set)
for n, v in pads.items():
    for r, x, y in v: byref[r].add(n)
for r, ns in byref.items():
    if not r.startswith('C') or 'GND' not in ns: continue
    best = math.inf
    for n in ns - {'GND'}:
        for (r1, x1, y1) in pads[n]:
            if r1 != r: continue
            for (r2, x2, y2) in pads[n]:
                if r2.startswith('U'): best = min(best, math.hypot(x1-x2, y1-y2))
    if best < math.inf: dec.append(best)
dec.sort()
ki = subprocess.run(['python3', 'keepin.py', sys.argv[1]], capture_output=True, text=True).stdout.splitlines()
print(json.dumps({'rf_total': round(sum(rf.values()), 1), 'rf': rf, 'dec_median': round(dec[len(dec)//2], 2), 'ratsnest_noGND': round(tot), 'keepin': ki[-2][:40], 'overlaps': ki[-1][:60]}))
