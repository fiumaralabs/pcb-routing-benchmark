"""Reconstructed routing reveal: replay the final copper net by net into frames."""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *
import shutil
final = sys.argv[1]; phase = sys.argv[2]; nframes = int(sys.argv[3])
tmp = W + '/out/_reveal.kicad_pcb'
shutil.copy(final, tmp); shutil.copy(W + '/out/c1.kicad_pro', W + '/out/_reveal.kicad_pro')
b = pcbnew.LoadBoard(tmp)
keep_zone_layers = {pcbnew.In1_Cu, pcbnew.In4_Cu}
items = [t for t in b.GetTracks() if not t.IsLocked()]
for t in items: b.Remove(t)
zones = [z for z in b.Zones() if z.GetLayer() not in keep_zone_layers]
for z in zones: b.Remove(z)
# order: by net, GND fanout vias first, then the rest
order = sorted(items, key=lambda t: (t.GetNetname() != 'GND', t.GetNetname(), t.Type() == pcbnew.PCB_VIA_T))
chunk = max(1, len(order) // nframes)
for i in range(0, len(order), chunk):
    for t in order[i:i + chunk]: b.Add(t)
    frame(b, phase, f'route {min(i + chunk, len(order))}/{len(order)} ({order[i].GetNetname()})', path=tmp, reconstructed=True)
for z in zones: b.Add(z)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
frame(b, 'pour', 'GND pours F/In2/In3/B', path=tmp, reconstructed=True)
