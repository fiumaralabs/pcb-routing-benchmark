"""GPIO0_AIN0 / GPIO1_AIN1 share a 0.68 mm F.Cu corridor (Y2 pads - CARRIER_SPI_MISO - J20 lands) that takes exactly
three tracks at 0.25 mm pitch; the 0.05 mm maze grid cannot hit that, so these two are laid at exact coordinates.
Also widens the autorouter's 0.095 mm necks to the 0.1 mm rule."""
import pcbnew
from lib import *
from maze import rip

b = pcbnew.LoadBoard(OUT)
b = rip(b, {'/Carrier pads/GPIO0_AIN0', '/Carrier pads/GPIO1_AIN1'})
(xa, _, _), (x5, y5, _) = pad(b, 'J20', '24'), pad(b, 'U5', '5')
(xb, _, _), (x6, y6, _) = pad(b, 'J20', '25'), pad(b, 'U5', '6')
track(b, '/Carrier pads/GPIO0_AIN0', [(xa, 14.9), (xa, 14.37), (xa + 0.30, 14.07), (x5 - 1.10, 14.07), (x5, 12.97), (x5, y5)], 0.127, lock=False)
fill(b); frame(b, 'route', 'scripted: GPIO0_AIN0 J20.24 -> U5.5 (exact-pitch corridor)')
track(b, '/Carrier pads/GPIO1_AIN1', [(xb, 14.9), (xb, 14.60), (xb + 0.28, 14.32), (x6 - 1.02, 14.32), (x6 - 0.10, 13.40),
                                      (x6 - 0.10, y6 + 0.11), (x6, y6 + 0.01), (x6, y6)], 0.127, lock=False)
fill(b); frame(b, 'route', 'scripted: GPIO1_AIN1 J20.25 -> U5.6 (exact-pitch corridor)')
n = 0
for t in b.GetTracks():
    if t.Type() != pcbnew.PCB_VIA_T and MM(t.GetWidth()) < 0.1:
        t.SetWidth(FMM(0.1)); n += 1
fill(b); frame(b, 'route', f'widen {n} autorouter necks 0.095 -> 0.1 mm')
print(stats(b))
