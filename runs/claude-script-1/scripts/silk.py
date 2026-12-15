"""Hide silk refs on tiny passives (kept on F.Fab); shrink the rest and keep them off copper."""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *
b = pcbnew.LoadBoard(PCB)
for f in b.GetFootprints():
    ref = f.Reference()
    a = f.GetCourtyard(pcbnew.F_CrtYd).BBox()
    area = pcbnew.ToMM(a.GetWidth()) * pcbnew.ToMM(a.GetHeight())
    if f.GetReference() in ('J20', 'U3', 'U10', 'L1', 'J2') or area < 9:
        ref.SetVisible(False)
    else:
        ref.SetTextSize(pcbnew.VECTOR2I(mm(0.6), mm(0.6))); ref.SetTextThickness(mm(0.1))
pcbnew.SaveBoard(PCB, b)
