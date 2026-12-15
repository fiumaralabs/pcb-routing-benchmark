"""Hand-scripted critical routes before autorouting: RF50 coplanar feeds, modem VIN bar, buck SW/output,
then the inner planes (In1 GND, In3 VDD_HOST_1V8 + VIN) and the Specctra DSN export."""
import pcbnew, sys
from lib import *

b = pcbnew.LoadBoard(OUT)
RFW = 0.199


def p(ref, n):
    x, y, _ = pad(b, ref, n)
    return (x, y)


# --- RF50: straight F.Cu coplanar lines, no vias -------------------------------------------------
track(b, '/Modem and SIM/LTE_ANT', [p('J1', '1'), p('U3', '35')], RFW)
frame(b, 'route', 'RF: LTE_ANT J1 -> U3.35 (straight CPW)')
track(b, '/GNSS/GNSS_ANT', [p('J10', '1'), p('U10', 'B9')], RFW)
frame(b, 'route', 'RF: GNSS_ANT J10 -> U10.B9 (straight CPW)')
track(b, '/Host and flash/HOST_RF', [p('U5', '31'), p('L4', '1')], RFW)
frame(b, 'route', 'RF: HOST_RF U5.31 -> L4')
for net, a, c, cap in [('RF_MATCH1', ('L4', '2'), ('L5', '1'), 'C40'), ('RF_MATCH2', ('L5', '2'), ('L6', '1'), 'C41'),
                       ('BLE_UFL', ('L6', '2'), ('J2', '1'), 'C42')]:
    A, C, K = p(*a), p(*c), p(cap, '1')
    tee = (A[0], K[1])                                   # shunt cap tees off the series line
    assert min(A[1], C[1]) < K[1] < max(A[1], C[1]) and abs(A[0] - C[0]) < 1e-6, (net, A, C, K)
    track(b, '/Host and flash/' + net, [A, tee, C], RFW)
    track(b, '/Host and flash/' + net, [tee, K], RFW)
    frame(b, 'route', f'RF: {net} + shunt {cap}')

# --- modem VIN: two fat bars J20.6/7 -> U3.42/43 with the cap bank hanging off them --------------
v42, v43 = p('U3', '42'), p('U3', '43')
j6, j7 = p('J20', '6'), p('J20', '7')
track(b, 'VIN', [(j6[0] + 0.6, v42[1]), v42], 0.6)
track(b, 'VIN', [(j7[0] + 0.6, j7[1]), (v43[0] - 1.35, j7[1]), (v43[0] - 1.35 + abs(v43[1] - j7[1]), v43[1]), v43], 0.6)
frame(b, 'route', 'power: VIN bars J20.6/7 -> U3.42/43')
c2, c3 = p('C2', '1'), p('C3', '1')
track(b, 'VIN', [c2, c3], 0.8)
frame(b, 'route', 'power: VIN bulk C2/C3 link')
c7, c5, c6, c1 = p('C7', '1'), p('C5', '1'), p('C6', '1'), p('C1', '1')
track(b, 'VIN', [c7, c5], 0.5)
track(b, 'VIN', [c6, (c6[0], j7[1]), c1], 0.4)
frame(b, 'route', 'power: VIN HF caps C7/C6/C5/C1')

# --- buck: short SW node, output straight onto J20.13 -------------------------------------------
track(b, '/Power/U1_SW', [p('U1', '5'), p('L1', '1')], 0.35)
frame(b, 'route', 'power: buck SW U1.5 -> L1')
l12, j13 = p('L1', '2'), p('J20', '13')
track(b, 'VDD_HOST_1V8', [l12, (j13[0] + 0.6, l12[1])], 0.5)
frame(b, 'route', 'power: buck out L1 -> J20.13')

# --- planes ------------------------------------------------------------------------------------
X, Y = BW / 2, BH / 2
zone(b, 'GND', 'In1.Cu', rect(-X, -Y, X, Y), clearance=0.15, min_w=0.15, name='GND_In1')
fill(b)
frame(b, 'pour', 'In1 GND reference plane')
VIN = [(-X, -9.0), (-8.0, -9.0), (-8.0, 3.9), (-5.2, 3.9), (-5.2, 8.0), (-9.6, 8.0), (-9.6, 4.3), (-X, 4.3)]
VDD = [(-X, -Y), (X, -Y), (X, Y), (-X, Y), (-X, 4.5), (-9.8, 4.5), (-9.8, 8.2), (-5.0, 8.2), (-5.0, 3.7),
       (-7.8, 3.7), (-7.8, -9.2), (-X, -9.2)]
zone(b, 'VIN', 'In3.Cu', VIN, clearance=0.2, min_w=0.2, name='VIN_In3')
zone(b, 'VDD_HOST_1V8', 'In3.Cu', VDD, clearance=0.2, min_w=0.2, name='VDD_In3')
fill(b)
frame(b, 'pour', 'In3 power planes VIN + VDD_HOST_1V8')
b.Save(OUT)
ok = pcbnew.ExportSpecctraDSN(b, f'{W}/route/c1.dsn')
print('dsn export', ok, stats(b))
