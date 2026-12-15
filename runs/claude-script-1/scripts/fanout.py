"""Pre-place GND via-in-pad on LGA/EP/U.FL ground pads so the router only does signals."""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *
src = sys.argv[1]; dst = sys.argv[2]
b = pcbnew.LoadBoard(src)
GND = b.GetNetsByName()['GND']
n = 0
def via(pos):
    global n
    v = pcbnew.PCB_VIA(b); v.SetPosition(pos); v.SetWidth(mm(0.3)); v.SetDrill(mm(0.15))
    v.SetNet(GND); v.SetViaType(pcbnew.VIATYPE_THROUGH); b.Add(v); n += 1
for f in b.GetFootprints():
    ref = f.GetReference()
    if ref not in ('U3', 'U5', 'U8', 'U10'): continue
    for p in f.Pads():
        if p.GetNetname() != 'GND' or not p.IsOnLayer(pcbnew.F_Cu): continue
        sz = p.GetSize(pcbnew.F_Cu)
        c = p.GetPosition()
        if ref == 'U5' and pcbnew.ToMM(sz.x) > 4:          # exposed pad: 3x3 thermal vias
            for dx in (-1.1, 0, 1.1):
                for dy in (-1.1, 0, 1.1):
                    via(c + pcbnew.VECTOR2I(mm(dx), mm(dy)))
        elif ref == 'U5':
            continue                                      # 0.2 mm QFN pins: route to EP instead
        elif ref in ('U1', 'Q1', 'Y1'):
            continue
        else:
            via(c)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(dst, b)
print('vias', n)
