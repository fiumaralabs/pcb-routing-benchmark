"""Board metrics for result.json (pcbnew) + DRC summary (drc.json)."""
import sys, json, statistics, collections
sys.path.insert(0, '/benchmark/runs/claudemax-script-2/scripts')
from common import *

b = pcbnew.LoadBoard(WD + '/out/c1.kicad_pcb')
d = json.load(open(WD + '/drc.json'))
sev = collections.Counter(v['severity'] for v in d['violations'])
types = collections.Counter(f"{v['type']}:{v['severity']}" for v in d['violations'])

tracks = [t for t in b.GetTracks() if t.Type() in (pcbnew.PCB_TRACE_T, pcbnew.PCB_ARC_T)]
vias = [t for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T]
L = lambda t: pcbnew.ToMM(t.GetLength())

rf = {}
for n in ['/Modem and SIM/LTE_ANT', '/GNSS/GNSS_ANT', '/Host and flash/HOST_RF', '/Host and flash/RF_MATCH1',
          '/Host and flash/RF_MATCH2', '/Host and flash/BLE_UFL']:
    ts = [t for t in tracks if t.GetNetname() == n]
    rf[n] = dict(vias=sum(1 for v in vias if v.GetNetname() == n), length_mm=round(sum(L(t) for t in ts), 2),
                 widths_mm=sorted({round(pcbnew.ToMM(t.GetWidth()), 3) for t in ts}),
                 layers=sorted({t.GetLayerName() for t in ts}))

# decoupling: every capacitor with one GND pad -> nearest IC (U*) pin on its other net
FP = list(b.GetFootprints())
ic_pins = collections.defaultdict(list)
for f in FP:
    if f.GetReference().startswith('U'):
        for p in f.Pads():
            if p.GetNetname():
                ic_pins[p.GetNetname()].append((f.GetReference() + '.' + p.GetNumber(), p.GetPosition()))
dec = {}
for f in FP:
    r = f.GetReference()
    if not r.startswith('C'):
        continue
    pads = [p for p in f.Pads() if p.GetNumber()]
    nets = {p.GetNetname() for p in pads}
    if 'GND' not in nets:
        continue
    for p in pads:
        n = p.GetNetname()
        if n != 'GND' and ic_pins.get(n):
            best = min(((p.GetPosition() - q).EuclideanNorm(), name) for name, q in ic_pins[n])
            dec[r] = dict(net=n, pin=best[1], mm=round(pcbnew.ToMM(best[0]), 2))
med = statistics.median(v['mm'] for v in dec.values())

bb = b.GetBoardEdgesBoundingBox()
res = dict(
    board_mm=[round(pcbnew.ToMM(bb.GetWidth()), 2), round(pcbnew.ToMM(bb.GetHeight()), 2)],
    board_area_mm2=round(pcbnew.ToMM(bb.GetWidth())*pcbnew.ToMM(bb.GetHeight()), 1),
    layers=6, footprints=len(FP), footprints_bottom=sum(1 for f in FP if f.IsFlipped()),
    drc=dict(unconnected=len(d['unconnected_items']), errors=sev.get('error', 0), warnings=sev.get('warning', 0),
             schematic_parity=len(d['schematic_parity']), by_type=dict(types)),
    vias=len(vias), track_segments=len(tracks), track_length_mm=round(sum(L(t) for t in tracks), 1),
    zones=len(list(b.Zones())),
    rf=rf,
    decoupling_median_mm=round(med, 2), decoupling=dec,
)
print(json.dumps(res, indent=1))
json.dump(res, open(WD + '/metrics.json', 'w'), indent=1)
