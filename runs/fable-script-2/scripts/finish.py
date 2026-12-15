# Finishing: hide silk reference designators (too dense for a 33x31 module; F.Fab keeps them), final refill.
import pcbnew, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from zones import fill
b = load()
for fp in b.GetFootprints():
    fp.Reference().SetVisible(False)
fill(b)
snap(b, "route", "silkscreen: reference designators hidden (kept on F.Fab)")
save(b)
