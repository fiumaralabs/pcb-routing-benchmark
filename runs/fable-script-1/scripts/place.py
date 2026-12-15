"""Placement for SOM-C1. Coordinates are mm relative to board centre (J20 origin); +x right, +y down.
usage: place.py [--frames]   (writes out/c1.kicad_pcb; with --frames also frames/NNNN.svg + log.jsonl)
"""
import pcbnew, sys, os, json, time, subprocess, shutil

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = f'{W}/input/hardware/c1/c1.kicad_pcb'
OUT = f'{W}/out/c1.kicad_pcb'
CX, CY = 100.0, 100.0          # board centre in KiCad page coords
BW, BH = 33.0, 31.0            # outline (J20 is sized for this)
KEEP = 1.5                     # castellation keep-in: pad inner edge (1.0) + 0.5
MM, FMM = pcbnew.ToMM, pcbnew.FromMM
DIRS = {'L': (-1, 0), 'R': (1, 0), 'U': (0, -1), 'D': (0, 1)}
CLI = '/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli'
LAYERS = 'F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Silkscreen,Edge.Cuts,F.Fab'

# (group, ref, x, y, rot)   rot = degrees, or 'nD' = "pad n faces Down" (L/R/U/D)
P = [
 ('carrier pads + outline', 'J20', 0, 0, 0),
 ('modem', 'U3', -1.1, -4.1, 0),
 ('LTE antenna', 'J1', -12.6, -11.2, '1R'),
 # modem VIN bank on the J20.6/7 -> U3.42/43 bar (smallest values at the pins)
 ('modem VIN bank', 'C7', -10.8, -2.9, '1D'), ('modem VIN bank', 'C6', -11.85, -2.9, '1D'),
 ('modem VIN bank', 'C5', -10.8, 0.2, '1U'), ('modem VIN bank', 'C1', -11.92, 0.25, '1U'),
 ('modem VIN bank', 'C4', -11.3, -4.4, '1L'),
 ('modem VIN bank', 'C2', -13.8, -4.3, '1D'), ('modem VIN bank', 'C3', -13.8, 1.6, '1U'),
 ('modem debug uart', 'R74', -11.4, -6.3, '2R'), ('modem debug uart', 'R75', -11.4, -5.5, '2R'),
 ('modem io decoupling', 'C22', 4.4, -13.4, '1L'),
 # SIM2 series R + EMI caps under J20.51-53
 ('SIM2', 'R24', -0.9, -13.47, '2L'), ('SIM2', 'R25', -2.87, -13.47, '2L'), ('SIM2', 'R26', -4.84, -13.47, '2L'),
 ('SIM2', 'C29', -6.58, -13.47, '1R'), ('SIM2', 'C27', 0.84, -13.47, '1L'), ('SIM2', 'C28', 2.35, -13.47, '1L'),
 # 1V8 buck: SW node short, output lands on J20.13
 ('buck', 'U1', -9.44, 6.99, 180), ('buck', 'L1', -12.85, 6.99, '2L'), ('buck', 'C8', -6.73, 6.99, '1L'),
 ('buck', 'C9', -13.5, 9.9, '1L'),
 # SIM1 at J20.16-20
 ('SIM1', 'C25', -7.715, 13.25, '1D'), ('SIM1', 'C24', -6.445, 13.25, '1D'), ('SIM1', 'C23', -5.175, 13.25, '1D'),
 ('SIM1', 'C26', -4.28, 13.25, '1D'),
 ('SIM1', 'R23', -7.715, 11.5, '2D'), ('SIM1', 'R22', -6.445, 11.5, '2D'), ('SIM1', 'R21', -5.175, 11.5, '2D'),
 ('SIM1', 'R27', -9.6, 12.9, '2D'),
 # modem power-key / reset FET
 ('modem control', 'Q1', -4.1, 5.65, 0), ('modem control', 'R66', -6.0, 5.13, '1R'), ('modem control', 'R67', -8.0, 5.13, '1R'),
 # host MCU
 ('host mcu', 'U5', 11.3, 9.3, 90),
 ('host decoupling', 'C33', 6.9, 6.75, '1D'), ('host decoupling', 'C34', 7.3, 5.11, '1R'),
 ('host decoupling', 'C32', 12.5, 13.5, '1R'), ('host decoupling', 'C31', 14.2, 13.5, '1R'),
 ('host decoupling', 'C30', 3.6, 6.3, '1R'),
 ('host dcdc', 'C35', 6.9, 8.5, '1U'), ('host dcdc', 'L3', 5.79, 7.4, '2D'), ('host dcdc', 'FB2', 5.79, 9.6, '1U'),
 ('host dcdc', 'C36', 6.9, 10.02, '1U'), ('host dcdc', 'C37', 5.5, 10.76, '1R'), ('host dcdc', 'C39', 4.3, 9.9, '1R'),
 ('host crystals', 'Y1', 9.35, 4.1, 270), ('host crystals', 'Y2', 5.53, 12.7, '2R'),
 # 2.4 GHz chain: U5.31 -> L4 -> L5 -> L6 -> J2, shunt caps on the right
 ('BLE RF', 'L4', 11.1, 4.85, '1D'), ('BLE RF', 'L5', 11.1, 3.34, '1D'), ('BLE RF', 'L6', 11.1, 1.83, '1D'),
 ('BLE RF', 'C40', 12.26, 4.095, '1L'), ('BLE RF', 'C41', 12.26, 2.585, '1L'), ('BLE RF', 'C42', 12.26, 1.4, '1L'),
 ('BLE RF', 'J2', 11.1, -1.36, '1D'),
 ('host reset', 'C44', 12.4, 5.1, '1L'), ('host reset', 'R33', 13.95, 5.1, '2L'),
 ('host reset', 'R34', 14.1, -10.75, '2D'), ('host reset', 'C45', 14.1, -12.5, '1D'),
 ('i2c pull-ups', 'R90', 14.4, 3.4, '2D'), ('i2c pull-ups', 'R91', 14.4, 1.3, '2D'),
 # flash
 ('flash', 'U8', -0.22, 10.6, 0), ('flash', 'C43', 1.3, 6.5, '1R'), ('flash', 'R32', -0.6, 6.5, '2R'),
 ('flash', 'R30', -2.4, 6.5, '2L'), ('flash', 'R31', -4.6, 9.2, '2D'),
 # modem <-> host 1k isolation row under the modem
 ('modem-host isolation', 'R71', 5.7, 5.1, '1R'), ('modem-host isolation', 'R70', 4.2, 5.1, '1R'),
 ('modem-host isolation', 'R69', 2.7, 5.1, '1R'), ('modem-host isolation', 'R68', 1.2, 5.1, '1R'),
 ('modem-host isolation', 'R73', -0.3, 5.1, '1R'), ('modem-host isolation', 'R72', -1.8, 5.1, '1R'),
 # GNSS
 ('GNSS', 'J10', 10.9, -12.1, '1D'), ('GNSS', 'U10', 12.4, -7.2, 90),
 ('GNSS', 'C81', 10.9, -3.95, '1L'), ('GNSS', 'C80', 13.0, -3.95, '1R'),
 ('GNSS', 'R81', 8.6, -8.7, '1U'), ('GNSS', 'R80', 8.6, -6.7, '1U'),
]


def cy_box(fp):
    bb = fp.GetCourtyard(pcbnew.F_CrtYd).BBox()
    return [MM(bb.GetLeft()) - CX, MM(bb.GetTop()) - CY, MM(bb.GetRight()) - CX, MM(bb.GetBottom()) - CY]


def put(b, ref, x, y, rot):
    fp = b.FindFootprintByReference(ref)
    fp.SetPosition(pcbnew.VECTOR2I(FMM(CX + x), FMM(CY + y)))
    if isinstance(rot, str):                      # pick the 90-degree rotation that points pad n the wanted way
        n, d = rot[:-1], DIRS[rot[-1]]
        best = None
        for r in (0, 90, 180, 270):
            fp.SetOrientationDegrees(r)
            pads = [p for p in fp.Pads() if p.GetNumber() == n]
            px = sum(p.GetPosition().x for p in pads) / len(pads) - fp.GetPosition().x
            py = sum(p.GetPosition().y for p in pads) / len(pads) - fp.GetPosition().y
            s = px * d[0] + py * d[1]
            if best is None or s > best[0]:
                best = (s, r)
        rot = best[1]
    fp.SetOrientationDegrees(rot)
    return fp


def check(b, placed):
    """courtyard overlap + keep-in self-check; returns list of problems"""
    bad, boxes = [], {}
    for ref in placed:
        fp = b.FindFootprintByReference(ref)
        if fp.GetLayer() != pcbnew.F_Cu:
            bad.append(f'{ref} not on top')
        if ref == 'J20':
            continue
        boxes[ref] = c = cy_box(fp)
        if c[0] < -BW / 2 + KEEP - 1e-6 or c[2] > BW / 2 - KEEP + 1e-6 or c[1] < -BH / 2 + KEEP - 1e-6 or c[3] > BH / 2 - KEEP + 1e-6:
            bad.append(f'{ref} in keep-in {[round(v, 3) for v in c]}')
    refs = sorted(boxes)
    for i, a in enumerate(refs):
        for c in refs[i + 1:]:
            A, B = boxes[a], boxes[c]
            if min(A[2], B[2]) - max(A[0], B[0]) > 1e-4 and min(A[3], B[3]) - max(A[1], B[1]) > 1e-4:
                bad.append(f'{a} x {c} overlap {round(min(A[2], B[2]) - max(A[0], B[0]), 3)} x {round(min(A[3], B[3]) - max(A[1], B[1]), 3)}')
    return bad


def frame(b, n, phase, step, placed, t0, extra=None):
    b.Save(OUT)
    subprocess.run([CLI, 'pcb', 'export', 'svg', '--layers', LAYERS, '--mode-single', '--fit-page-to-board',
                    '--exclude-drawing-sheet', '-o', f'{W}/frames/{n:04d}.svg', OUT],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    b.BuildConnectivity()
    rec = dict(frame=n, t=round(time.time() - t0, 1), phase=phase, step=step, placed=placed,
               vias=sum(1 for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T),
               unrouted=b.GetConnectivity().GetUnconnectedCount(False))
    rec.update(extra or {})
    with open(f'{W}/frames/log.jsonl', 'a') as f:
        f.write(json.dumps(rec) + '\n')


def main():
    frames = '--frames' in sys.argv
    t0 = float(open(f'{W}/.start_ts').read())
    b = pcbnew.LoadBoard(SRC)
    assert len(P) == 78 and len({p[1] for p in P}) == 78, len(P)
    if frames:
        for f in os.listdir(f'{W}/frames'):
            os.remove(f'{W}/frames/{f}')
    n = 0
    for i, (grp, ref, x, y, rot) in enumerate(P):
        put(b, ref, x, y, rot)
        if ref == 'J20':                          # outline right after the pad ring
            r = pcbnew.PCB_SHAPE(b)
            r.SetShape(pcbnew.SHAPE_T_RECT)
            r.SetStart(pcbnew.VECTOR2I(FMM(CX - BW / 2), FMM(CY - BH / 2)))
            r.SetEnd(pcbnew.VECTOR2I(FMM(CX + BW / 2), FMM(CY + BH / 2)))
            r.SetLayer(pcbnew.Edge_Cuts)
            r.SetWidth(FMM(0.1))
            b.Add(r)
        if frames:
            n += 1
            frame(b, n, 'place', f'{grp}: {ref}', i + 1, t0)
    bad = check(b, [p[1] for p in P])
    b.Save(OUT)
    # report pads whose position the routing scripts rely on
    for ref, num in [('J1', '1'), ('U3', '35'), ('U5', '31'), ('L4', '1'), ('J2', '1'), ('U10', 'B9'), ('J10', '1'),
                     ('Y1', '1'), ('U1', '5'), ('L1', '1'), ('U5', '45'), ('C35', '1'), ('U3', '42'), ('C7', '1')]:
        fp = b.FindFootprintByReference(ref)
        for p in fp.Pads():
            if p.GetNumber() == num:
                print(ref, num, p.GetNetname(), round(MM(p.GetPosition().x) - CX, 3), round(MM(p.GetPosition().y) - CY, 3))
                break
    print('problems:', len(bad))
    for s in bad:
        print('  ', s)
    return bad


if __name__ == '__main__':
    sys.exit(1 if main() else 0)
