"""Assembly-drawing designators: centre each reference on its own part on F.Fab, sized to fit the pad span
(they were left at their old silk positions, on top of each other)."""
import pcbnew
from lib import *

b = pcbnew.LoadBoard(OUT)
n = 0
for f in b.GetFootprints():
    r = f.Reference()
    pads = [p.GetBoundingBox() for p in f.Pads() if p.IsOnLayer(pcbnew.F_Cu)]
    if f.GetReference() == 'J20' or r.GetLayer() != pcbnew.F_Fab or not pads:
        continue
    x0, y0 = min(p.GetLeft() for p in pads), min(p.GetTop() for p in pads)
    x1, y1 = max(p.GetRight() for p in pads), max(p.GetBottom() for p in pads)
    w, h = MM(x1 - x0), MM(y1 - y0)
    size = max(0.25, min(0.8, 0.6 * min(w, h), max(w, h) / (0.8 * len(f.GetReference()))))
    r.SetPosition(pcbnew.VECTOR2I((x0 + x1) // 2, (y0 + y1) // 2))
    r.SetTextAngleDegrees(0 if w >= h else 90)
    r.SetTextSize(pcbnew.VECTOR2I(FMM(size), FMM(size))); r.SetTextThickness(FMM(size * 0.15))
    r.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER); r.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
    n += 1
frame(b, 'place', f'assembly layer: {n} designators centred on their parts (F.Fab)')
print('centred', n)
