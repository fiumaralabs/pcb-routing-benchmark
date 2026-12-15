"""RF lines (GCPW on F.Cu), power planes, then DSN export for Freerouting."""
import sys
sys.path.insert(0, '/benchmark/runs/claudemax-script-2/scripts')
from common import *

b = pcbnew.LoadBoard(WD + '/out/c1.kicad_pcb')
NET = {n.GetNetname(): n for n in b.GetNetsByNetcode().values()}
FP = {f.GetReference(): f for f in b.GetFootprints()}

def pad(ref, num):
    return next(rel(p.GetPosition()) for p in FP[ref].Pads() if p.GetNumber() == num)

def track(net, pts, w=0.199, layer=pcbnew.F_Cu):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(b)
        t.SetStart(P(x0, y0)); t.SetEnd(P(x1, y1))
        t.SetWidth(MM(w)); t.SetLayer(layer); t.SetNet(NET[net])
        b.Add(t)

# ---- RF: every antenna-side net on F.Cu, 0.199 mm, no vias
j1 = pad('J1', '1'); u335 = pad('U3', '35')
track('/Modem and SIM/LTE_ANT', [j1, (u335[0] - 0.5, j1[1]), (u335[0], j1[1] + 0.5), u335])
snap(b, 'route', 'LTE_ANT J1 -> U3.35', placed=78, unrouted=None)

u531 = pad('U5', '31'); l4 = (pad('L4', '1'), pad('L4', '2')); l5 = (pad('L5', '1'), pad('L5', '2'))
l6 = (pad('L6', '1'), pad('L6', '2'))
track('/Host and flash/HOST_RF', [u531, l4[0]])
track('/Host and flash/RF_MATCH1', [l4[1], l5[0]])
c40 = pad('C40', '1'); track('/Host and flash/RF_MATCH1', [(l4[1][0], c40[1]), c40])
track('/Host and flash/RF_MATCH2', [l5[1], l6[0]])
c41 = pad('C41', '1'); track('/Host and flash/RF_MATCH2', [(l5[1][0], c41[1]), c41])
j2 = pad('J2', '1'); c42 = pad('C42', '1')
# enter the U.FL signal pad through its keepout notch (from below)
track('/Host and flash/BLE_UFL', [l6[1], (j2[0] - 0.5, l6[1][1]), (j2[0], l6[1][1] - 0.5), j2])
track('/Host and flash/BLE_UFL', [l6[1], c42])
snap(b, 'route', 'BLE pi-match chain U5.31 -> J2', placed=78, unrouted=None)

b9 = pad('U10', 'B9'); j10 = pad('J10', '1')
# out of the LGA bottom row, round the A-column and into the J10 notch from the left
x0, y0 = b9; xr = x0 + 1.0
track('/GNSS/GNSS_ANT', [b9, (x0, y0 + 0.35), (x0 + 0.25, y0 + 0.6), (xr - 0.25, y0 + 0.6), (xr, y0 + 0.35),
                         (xr, j10[1] + 0.25), (xr + 0.25, j10[1]), j10])
snap(b, 'route', 'GNSS_ANT U10.B9 -> J10', placed=78, unrouted=None)

# ---- planes
def zone(net, layer, pts, prio=0, clearance=0.15, name=''):
    z = pcbnew.ZONE(b)
    z.SetLayer(layer); z.SetNet(NET[net]); z.SetAssignedPriority(prio)
    z.SetLocalClearance(MM(clearance)); z.SetMinThickness(MM(0.15))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    z.SetZoneName(name)
    ol = z.Outline(); ol.NewOutline()
    for x, y in pts:
        ol.Append(MM(OX + x), MM(OY + y))
    b.Add(z)
    return z

BOARD = [(-16.5, -15.5), (16.5, -15.5), (16.5, 15.5), (-16.5, 15.5)]
zone('GND', pcbnew.In1_Cu, BOARD, name='GND plane')
zone('VDD_HOST_1V8', pcbnew.In3_Cu, BOARD, name='1V8 plane')
# VIN: F.Cu strip pads 6/7 -> U3.42/43 (+ bank caps), B.Cu pour feeding buck and bulk caps
zone('VIN', pcbnew.F_Cu, [(-16.5, -2.35), (-10.2, -2.35), (-10.2, 0.15), (-16.5, 0.15)], prio=2, name='VIN feed')
zone('VIN', pcbnew.B_Cu, [(-16.5, -3.0), (-7.4, -3.0), (-7.4, 15.5), (-16.5, 15.5)], prio=2, name='VIN pour')
b.SetLayerType(pcbnew.In1_Cu, pcbnew.LT_POWER)
b.SetLayerType(pcbnew.In3_Cu, pcbnew.LT_POWER)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
snap(b, 'pour', 'GND plane In1, 1V8 plane In3, VIN pours', placed=78, unrouted=None)
pcbnew.SaveBoard(WD + '/route/prepped.kicad_pcb', b)
ok = pcbnew.ExportSpecctraDSN(b, WD + '/route/c1.dsn')
print('dsn', ok)
