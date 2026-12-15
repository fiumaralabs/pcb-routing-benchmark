import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *
b = pcbnew.LoadBoard(PCB)
nets = b.GetNetsByName()
def seg(net, *pts):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(b); t.SetStart(P(x0, y0)); t.SetEnd(P(x1, y1))
        t.SetWidth(mm(0.199)); t.SetLayer(pcbnew.F_Cu); t.SetNet(nets[net]); t.SetLocked(True); b.Add(t)
LTE, GNSS = '/Modem and SIM/LTE_ANT', '/GNSS/GNSS_ANT'
H = '/Host and flash/'
seg(LTE, (-11.25, -4.325), (-11.25, -1.8))
frame(b, 'route', 'RF: LTE J1-U3')
seg(GNSS, (-0.5, -8.5), (0.0, -8.5), (1.6, -10.1), (1.6, -10.425))
frame(b, 'route', 'RF: GNSS U10-J10')
seg(H + 'HOST_RF', (10.3, -5.4375), (10.3, -6.68))
seg(H + 'RF_MATCH1', (10.3, -7.32), (10.3, -8.23)); seg(H + 'RF_MATCH1', (11.24, -7.8), (10.3, -7.8))
seg(H + 'RF_MATCH2', (10.3, -8.87), (10.3, -9.78)); seg(H + 'RF_MATCH2', (11.24, -9.35), (10.3, -9.35))
seg(H + 'BLE_UFL', (10.3, -10.42), (10.3, -11.4), (11.2, -12.3), (12.375, -12.3))
c42 = [p for p in b.FindFootprintByReference('C42').Pads() if p.GetNumber() == '1'][0]
seg(H + 'BLE_UFL', (rel(c42.GetPosition())[0], -12.3), rel(c42.GetPosition()))
frame(b, 'route', 'RF: BLE match U5-J2')
