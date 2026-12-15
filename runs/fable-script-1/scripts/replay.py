"""Reconstructed reveal of the Freerouting result: replay its tracks net by net on the pre-routed board.
usage: replay.py dump   (routed OUT -> route/routed.json)
       replay.py play   (pre-routed board + json -> OUT, frames per net, log lines marked reconstructed)"""
import pcbnew, sys, json, shutil, collections
from lib import *

J = f'{W}/route/routed.json'
if sys.argv[1] == 'dump':
    b = pcbnew.LoadBoard(OUT)
    items = []
    for t in b.GetTracks():
        if t.IsLocked():
            continue
        if t.Type() == pcbnew.PCB_VIA_T:
            items.append(dict(net=t.GetNetname(), via=[t.GetPosition().x, t.GetPosition().y, t.GetFrontWidth(), t.GetDrillValue()]))
        else:
            items.append(dict(net=t.GetNetname(), layer=t.GetLayerName(),
                              seg=[t.GetStart().x, t.GetStart().y, t.GetEnd().x, t.GetEnd().y, t.GetWidth()]))
    json.dump(items, open(J, 'w'))
    print('dumped', len(items))
else:
    shutil.copy(f'{W}/route/preroute.kicad_pcb', OUT)
    b = pcbnew.LoadBoard(OUT)
    by = collections.defaultdict(list)
    for it in json.load(open(J)):
        by[it['net']].append(it)
    for net in sorted(by, key=lambda n: (n == 'GND', n not in ('VIN', 'VDD_HOST_1V8'), n)):
        ni, its = b.FindNet(net), by[net]
        for k in range(0, len(its), 14):                      # big nets (GND) appear in a few steps
            for it in its[k:k + 14]:
                if 'via' in it:
                    x, y, d, dr = it['via']
                    v = pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(x, y)); v.SetNet(ni)
                    v.SetViaType(pcbnew.VIATYPE_THROUGH); v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
                    v.SetWidth(pcbnew.F_Cu, d); v.SetDrill(dr); b.Add(v)
                else:
                    x1, y1, x2, y2, w = it['seg']
                    t = pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I(x1, y1)); t.SetEnd(pcbnew.VECTOR2I(x2, y2))
                    t.SetWidth(w); t.SetLayer(L[it['layer']]); t.SetNet(ni); b.Add(t)
            fill(b)
            frame(b, 'route', f'autoroute (Freerouting 2.6.0): {net.split("/")[-1]}', extra={'reconstructed': True})
    b.Save(OUT)
    print(stats(b), next_frame() - 1)
