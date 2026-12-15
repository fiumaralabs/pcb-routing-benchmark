import sys, json, math, statistics; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *
b = pcbnew.LoadBoard(sys.argv[1] if len(sys.argv) > 1 else PCB)
tr = [t for t in b.GetTracks() if t.Type() != pcbnew.PCB_VIA_T]
vias = [t for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T]
L = sum(t.GetLength() for t in tr) / 1e6
rf = {}
for n in ['/Modem and SIM/LTE_ANT', '/GNSS/GNSS_ANT', '/Host and flash/HOST_RF', '/Host and flash/RF_MATCH1',
          '/Host and flash/RF_MATCH2', '/Host and flash/BLE_UFL']:
    ts = [t for t in tr if t.GetNetname() == n]
    rf[n] = dict(length_mm=round(sum(t.GetLength() for t in ts) / 1e6, 3),
                 vias=sum(1 for v in vias if v.GetNetname() == n),
                 widths_mm=sorted({round(pcbnew.ToMM(t.GetWidth()), 3) for t in ts}),
                 layers=sorted({t.GetLayerName() for t in ts}))
dec = {}
for f in b.GetFootprints():
    r = f.GetReference()
    if not r.startswith('C'): continue
    pads = [p for p in f.Pads() if p.GetNumber() in ('1', '2')]
    pn = [p for p in pads if p.GetNetname() != 'GND']
    if len(pn) != 1 or len(pads) != 2: continue
    p = pn[0]; best = None
    for g in b.GetFootprints():
        if not g.GetReference().startswith('U'): continue
        for q in g.Pads():
            if q.GetNetname() == p.GetNetname():
                d = (q.GetPosition() - p.GetPosition()).EuclideanNorm() / 1e6
                if best is None or d < best[0]: best = (d, f'{g.GetReference()}.{q.GetNumber()}')
    if best: dec[r] = (round(best[0], 2), best[1], p.GetNetname())
out = dict(tracks=len(tr), vias=len(vias), track_length_mm=round(L, 1), rf=rf,
           decoupling=dec, decoupling_median_mm=round(statistics.median(v[0] for v in dec.values()), 2),
           layer_use={pcbnew.BOARD.GetStandardLayerName(l): round(sum(t.GetLength() for t in tr if t.GetLayer() == l) / 1e6, 1)
                      for l in (pcbnew.F_Cu, pcbnew.In2_Cu, pcbnew.In3_Cu, pcbnew.B_Cu)})
print(json.dumps(out, indent=1))
