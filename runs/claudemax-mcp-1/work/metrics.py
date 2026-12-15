# Read-only metrics for result.json
import json, math, statistics, collections, pcbnew
b = pcbnew.LoadBoard('out/c1.kicad_pcb'); mm = pcbnew.ToMM
segs = [t for t in b.GetTracks() if t.GetClass() == 'PCB_TRACK']
arcs = [t for t in b.GetTracks() if t.GetClass() == 'PCB_ARC']
vias = [t for t in b.GetTracks() if t.GetClass() == 'PCB_VIA']
L = sum(mm(t.GetLength()) for t in segs + arcs)
per_layer = collections.Counter()
for t in segs + arcs: per_layer[b.GetLayerName(t.GetLayer())] += mm(t.GetLength())
vsz = collections.Counter((round(mm(v.GetWidth(pcbnew.F_Cu)), 2), round(mm(v.GetDrillValue()), 2)) for v in vias)
vnet = collections.Counter('GND' if v.GetNetname() == 'GND' else ('power' if v.GetNetname() in ('VIN', 'VDD_HOST_1V8') else 'signal') for v in vias)
rf = {}
for n in ['/Modem and SIM/LTE_ANT', '/GNSS/GNSS_ANT', '/Host and flash/HOST_RF', '/Host and flash/RF_MATCH1', '/Host and flash/RF_MATCH2', '/Host and flash/BLE_UFL']:
    ts = [t for t in segs if t.GetNetname() == n]
    rf[n] = dict(length_mm=round(sum(mm(t.GetLength()) for t in ts), 3), vias=sum(1 for v in vias if v.GetNetname() == n),
                 widths_mm=sorted(set(round(mm(t.GetWidth()), 3) for t in ts)), layers=sorted(set(b.GetLayerName(t.GetLayer()) for t in ts)))
# decoupling: caps with one GND pad and one pad on a supply/regulator net; nearest IC pad on that net
ICS = {'U1', 'U3', 'U5', 'U8', 'U10'}
dec = []
for fp in b.GetFootprints():
    r = fp.GetReference()
    if not r.startswith('C'): continue
    nets = [p.GetNetname() for p in fp.Pads() if p.GetNetname()]
    if 'GND' not in nets: continue
    pw = [p for p in fp.Pads() if p.GetNetname() not in ('GND', '') and p.GetNetname() in ('VIN', 'VDD_HOST_1V8', 'MODEM_IO_1V8', '/Host and flash/HOST_DECA', '/Host and flash/HOST_DECD', '/SIM1_VOUT')]
    if not pw: continue
    p = pw[0]; best = None
    for ic in b.GetFootprints():
        if ic.GetReference() not in ICS: continue
        for q in ic.Pads():
            if q.GetNetname() == p.GetNetname():
                d = math.hypot(mm(p.GetPosition().x - q.GetPosition().x), mm(p.GetPosition().y - q.GetPosition().y))
                if best is None or d < best[0]: best = (d, f'{ic.GetReference()}.{q.GetNumber()}')
    if best: dec.append(dict(cap=r, net=p.GetNetname().split('/')[-1], ic_pin=best[1], dist_mm=round(best[0], 2)))
dec.sort(key=lambda x: x['dist_mm'])
# keep-in / side checks
bad = []
for fp in b.GetFootprints():
    if fp.GetReference() == 'J20': continue
    if fp.GetLayer() != pcbnew.F_Cu: bad.append(fp.GetReference() + ' not top')
    c = fp.GetCourtyard(pcbnew.F_CrtYd).BBox()
    x0, y0, x1, y1 = mm(c.GetX()) - 100, mm(c.GetY()) - 100, mm(c.GetRight()) - 100, mm(c.GetBottom()) - 100
    if x0 < -15.0 - 1e-3 or x1 > 15.0 + 1e-3 or y0 < -14.0 - 1e-3 or y1 > 14.0 + 1e-3: bad.append(f'{fp.GetReference()} keep-in {x0:.2f},{y0:.2f},{x1:.2f},{y1:.2f}')
out = dict(track_length_mm=round(L, 1), track_segments=len(segs), arcs=len(arcs), track_length_per_layer_mm={k: round(v, 1) for k, v in per_layer.items()},
           vias_total=len(vias), via_sizes={f'{k[0]}/{k[1]}': v for k, v in vsz.items()}, vias_by_kind=dict(vnet), rf_nets=rf,
           decoupling_median_mm=round(statistics.median(d['dist_mm'] for d in dec), 2), decoupling_mean_mm=round(statistics.mean(d['dist_mm'] for d in dec), 2),
           decoupling=dec, keepin_or_side_violations=bad, footprints=len(list(b.GetFootprints())),
           zones=[(b.GetLayerName(z.GetLayer()), z.GetNetname()) for z in b.Zones()])
json.dump(out, open('work/metrics.json', 'w'), indent=1)
print(json.dumps({k: v for k, v in out.items() if k != 'decoupling'}, indent=1))
print('decoupling:', [(d['cap'], d['ic_pin'], d['dist_mm']) for d in dec])
