# Add the pours one by one (frame per pour): F.Cu GND, In1 GND reference, In3 1V8 plane, In2/In4/B.Cu GND fill.
import pcbnew, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from zones import zone, fill, RECT
b = load()
for nm, layers, name, step in [("GND", ["In1.Cu"], "GND_REF", "In1 solid GND reference plane"),
                               ("VDD_HOST_1V8", ["In3.Cu"], "1V8", "In3 VDD_HOST_1V8 plane"),
                               ("GND", ["F.Cu"], "GND_F", "F.Cu GND pour (coplanar ground for RF)"),
                               ("GND", ["In2.Cu", "In4.Cu", "B.Cu"], "GND_FILL", "In2/In4/B.Cu GND fill")]:
    zone(b, nm, layers, RECT, name=name); fill(b)
    snap(b, "pour", step)
save(b)
