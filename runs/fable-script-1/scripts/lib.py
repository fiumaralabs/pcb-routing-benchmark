"""Shared helpers for the routing scripts (board-centre-relative mm in, KiCad units out)."""
import pcbnew, os, json, time, subprocess

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = f'{W}/out/c1.kicad_pcb'
CX, CY, BW, BH = 100.0, 100.0, 33.0, 31.0
MM, FMM = pcbnew.ToMM, pcbnew.FromMM
CLI = '/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli'
LAYERS = 'F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Silkscreen,Edge.Cuts,F.Fab'
RF_NETS = ['/Modem and SIM/LTE_ANT', '/GNSS/GNSS_ANT', '/Host and flash/HOST_RF', '/Host and flash/RF_MATCH1',
           '/Host and flash/RF_MATCH2', '/Host and flash/BLE_UFL']
L = {n: getattr(pcbnew, n.replace('.', '_')) for n in ['F.Cu', 'In1.Cu', 'In2.Cu', 'In3.Cu', 'In4.Cu', 'B.Cu']}


def V(x, y):
    return pcbnew.VECTOR2I(FMM(CX + x), FMM(CY + y))


def pad(b, ref, num):
    """(x, y, pad) of the first pad `num` of `ref`, board-centre-relative mm"""
    for p in b.FindFootprintByReference(ref).Pads():
        if p.GetNumber() == num:
            return MM(p.GetPosition().x) - CX, MM(p.GetPosition().y) - CY, p
    raise KeyError((ref, num))


def track(b, net, pts, w, layer='F.Cu', lock=True):
    """polyline of segments on `net` (name or NETINFO_ITEM)"""
    ni = b.FindNet(net) if isinstance(net, str) else net
    assert ni is not None, net
    out = []
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        if abs(x1 - x2) < 1e-6 and abs(y1 - y2) < 1e-6:
            continue
        t = pcbnew.PCB_TRACK(b)
        t.SetStart(V(x1, y1)); t.SetEnd(V(x2, y2)); t.SetWidth(FMM(w)); t.SetLayer(L[layer]); t.SetNet(ni)
        t.SetLocked(lock)
        b.Add(t); out.append(t)
    return out


def via(b, net, x, y, d=0.3, drill=0.15, lock=False):
    ni = b.FindNet(net) if isinstance(net, str) else net
    v = pcbnew.PCB_VIA(b)
    v.SetPosition(V(x, y)); v.SetNet(ni)
    v.SetViaType(pcbnew.VIATYPE_THROUGH)
    v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
    v.SetWidth(pcbnew.F_Cu, FMM(d)) if hasattr(v, 'GetFrontWidth') else v.SetWidth(FMM(d))
    v.SetDrill(FMM(drill)); v.SetLocked(lock)
    b.Add(v)
    return v


def zone(b, net, layer, pts, clearance=0.15, min_w=0.15, prio=0, name=''):
    z = pcbnew.ZONE(b)
    z.SetLayer(L[layer]); z.SetNetCode(b.FindNet(net).GetNetCode())
    o = z.Outline(); o.NewOutline()
    for x, y in pts:
        o.Append(FMM(CX + x), FMM(CY + y))
    z.SetLocalClearance(FMM(clearance)); z.SetMinThickness(FMM(min_w))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)          # solid: no starved thermals on fine-pitch GND pads
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    z.SetAssignedPriority(prio); z.SetZoneName(name)
    b.Add(z)
    return z


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def fill(b):
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())


def stats(b):
    b.BuildConnectivity()
    tr = list(b.GetTracks())
    return dict(vias=sum(1 for t in tr if t.Type() == pcbnew.PCB_VIA_T),
                track_mm=round(sum(MM(t.GetLength()) for t in tr if t.Type() != pcbnew.PCB_VIA_T), 2),
                unrouted=b.GetConnectivity().GetUnconnectedCount(False))


def next_frame():
    ns = [int(f[:4]) for f in os.listdir(f'{W}/frames') if f.endswith('.svg')]
    return max(ns, default=0) + 1


def frame(b, phase, step, extra=None, path=None):
    """save board, export the mandated SVG frame, append a log line"""
    n = next_frame()
    p = path or OUT
    b.Save(p)
    subprocess.run([CLI, 'pcb', 'export', 'svg', '--layers', LAYERS, '--mode-single', '--fit-page-to-board',
                    '--exclude-drawing-sheet', '-o', f'{W}/frames/{n:04d}.svg', p],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    s = stats(b)
    rec = dict(frame=n, t=round(time.time() - float(open(f'{W}/.start_ts').read()), 1), phase=phase, step=step,
               placed=78, vias=s['vias'], unrouted=s['unrouted'])
    rec.update(extra or {})
    with open(f'{W}/frames/log.jsonl', 'a') as f:
        f.write(json.dumps(rec) + '\n')
    return n
