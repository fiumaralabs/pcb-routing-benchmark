"""Import the Freerouting session on top of the pre-routed board and clean it up.
usage: route_post.py session.ses   (reads route/preroute.kicad_pcb, writes out/c1.kicad_pcb)"""
import pcbnew, sys, collections, shutil
from lib import *

shutil.copy(f'{W}/route/preroute.kicad_pcb', OUT)   # load from out/ so Save() keeps the real c1.kicad_pro beside it
b = pcbnew.LoadBoard(OUT)
assert pcbnew.ImportSpecctraSES(b, sys.argv[1])
npads = collections.Counter(p.GetNetname() for p in b.GetPads())
tracks = list(b.GetTracks())                      # one snapshot: GetTracks() breaks in SWIG after Remove()
for n in RF_NETS:                                 # antenna nets must still be exactly the scripted F.Cu lines
    its = [t for t in tracks if t.GetNetname() == n]
    assert its and all(t.Type() != pcbnew.PCB_VIA_T and t.GetLayerName() == 'F.Cu' and abs(MM(t.GetWidth()) - 0.199) < 1e-6
                       and t.IsLocked() for t in its), n
drop = 0
for t in tracks:
    if npads[t.GetNetname()] < 2:                 # Freerouting "fanout" stubs on single-pad (NC) nets
        b.RemoveNative(t); drop += 1
    elif t.Type() == pcbnew.PCB_VIA_T and MM(t.GetFrontWidth()) < 0.4:
        t.SetWidth(pcbnew.F_Cu, FMM(0.3)); t.SetDrill(FMM(0.15))   # routed with a 0.35 keep-out via (hole clearance)
fill(b)
b.Save(OUT)
print('dropped NC-net items', drop)
