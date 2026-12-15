"""Dense module: every silk warning is a reference designator over a neighbour's pad / outline / designator, so the
designators leave the silkscreen: hidden where the footprint already prints ${REFERENCE} on F.Fab, else moved to F.Fab."""
import pcbnew
from lib import *

b = pcbnew.LoadBoard(OUT)
moved = hidden = 0
for f in b.GetFootprints():
    r = f.Reference()
    if r.GetLayer() != pcbnew.F_SilkS:
        continue
    if any(g.GetLayer() == pcbnew.F_Fab and 'REFERENCE' in g.GetText() for g in f.GraphicalItems() if hasattr(g, 'GetText')):
        r.SetVisible(False); hidden += 1
    else:
        r.SetLayer(pcbnew.F_Fab); moved += 1
frame(b, 'place', f'silk clean-up: {moved} designators moved to F.Fab, {hidden} hidden (already on F.Fab)')
print('moved', moved, 'hidden', hidden)
