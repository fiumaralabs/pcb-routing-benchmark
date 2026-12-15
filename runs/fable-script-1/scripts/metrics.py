"""numbers for result.json -> logs/metrics.json: board, vias, track length, RF nets, decoupling distances"""
import pcbnew, json, statistics, collections, math
from lib import *

b = pcbnew.LoadBoard(OUT)
tr = list(b.GetTracks())
vias = [t for t in tr if t.Type() == pcbnew.PCB_VIA_T]
segs = [t for t in tr if t.Type() != pcbnew.PCB_VIA_T]
lay = collections.Counter()
for t in segs:
    lay[t.GetLayerName()] += MM(t.GetLength())
kind = lambda n: 'gnd' if n == 'GND' else 'power' if n in ('VIN', 'VDD_HOST_1V8') else 'signal'
rf = {}
for n in RF_NETS:
    s = [t for t in segs if t.GetNetname() == n]
    rf[n] = dict(length_mm=round(sum(MM(t.GetLength()) for t in s), 3), vias=sum(v.GetNetname() == n for v in vias),
                 widths_mm=sorted({round(MM(t.GetWidth()), 3) for t in s}), layers=sorted({t.GetLayerName() for t in s}))
ic = collections.defaultdict(list)
for p in b.GetPads():
    ref = p.GetParentFootprint().GetReference()
    if ref.startswith('U') and p.GetNetname():
        ic[p.GetNetname()].append((ref + '.' + p.GetNumber(), p.GetPosition()))
dec = {}
for f in b.GetFootprints():
    pw = [p for p in f.Pads() if p.GetNetname() not in ('', 'GND')]
    net = pw[0].GetNetname() if pw else ''
    if (not f.GetReference().startswith('C') or len({p.GetNetname() for p in pw}) != 1 or not any(p.GetNetname() == 'GND' for p in f.Pads())
            or net in RF_NETS or 'XC' in net or 'XL' in net or net not in ic):
        continue                                       # only caps from one IC-pin net to GND; not RF shunts / crystal loads
    d, pin = min((math.hypot(MM(p.GetPosition().x - q.x), MM(p.GetPosition().y - q.y)), name) for p in pw for name, q in ic[net])
    dec[f.GetReference()] = dict(net=net, mm=round(d, 2), pin=pin)
vip = collections.Counter()                            # vias whose centre sits in a top-side pad
for v in vias:
    hit = next((p for p in b.GetPads() if p.IsOnLayer(pcbnew.F_Cu) and p.HitTest(v.GetPosition())), None)
    if hit:
        vip[f"{kind(v.GetNetname())}:{hit.GetParentFootprint().GetReference()}"] += 1
bb = b.GetBoardEdgesBoundingBox()
ds = sorted(v['mm'] for v in dec.values())
m = dict(board_mm=[round(MM(bb.GetWidth()), 2), round(MM(bb.GetHeight()), 2)], footprints=len(b.GetFootprints()),
         footprints_front=sum(not f.IsFlipped() for f in b.GetFootprints()),
         vias=dict(total=len(vias), **collections.Counter(kind(v.GetNetname()) for v in vias)),
         via_in_pad=dict(sorted(vip.items())),
         via_sizes=sorted({(round(MM(v.GetFrontWidth()), 3), round(MM(v.GetDrillValue()), 3)) for v in vias}),
         track_mm=dict(total=round(sum(lay.values()), 1), **{k: round(v, 1) for k, v in sorted(lay.items())}),
         min_track_mm=min(round(MM(t.GetWidth()), 4) for t in segs), unrouted=b.GetConnectivity().GetUnconnectedCount(False),
         rf=rf, decoupling=dict(n=len(ds), median_mm=statistics.median(ds), mean_mm=round(statistics.mean(ds), 2), max_mm=ds[-1], caps=dec),
         zones=sorted(f'{z.GetZoneName()}:{z.GetNetname()}@{z.GetLayerName()}' for z in b.Zones() if not z.GetIsRuleArea()))
json.dump(m, open(f'{W}/logs/metrics.json', 'w'), indent=1)
print(json.dumps({k: v for k, v in m.items() if k != 'decoupling'}))
print('decoupling', {k: v for k, v in m['decoupling'].items() if k != 'caps'}, ' '.join(f"{k}:{v['mm']}>{v['pin']}" for k, v in sorted(dec.items(), key=lambda kv: -kv[1]['mm'])))
