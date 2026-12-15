"""import a Freerouting session into a copy of the board and print per-net stats. usage: ses_stats.py in.ses out.kicad_pcb"""
import pcbnew, sys, collections
from lib import *

b = pcbnew.LoadBoard(OUT)
print('import', pcbnew.ImportSpecctraSES(b, sys.argv[1]))
ln, vi, lay = collections.Counter(), collections.Counter(), collections.Counter()
for t in b.GetTracks():
    if t.Type() == pcbnew.PCB_VIA_T:
        vi[t.GetNetname()] += 1
    else:
        ln[t.GetNetname()] += MM(t.GetLength()); lay[t.GetLayerName()] += MM(t.GetLength())
fill(b)
print(stats(b))
print('layers', {k: round(v, 1) for k, v in lay.items()})
print('len top', [(k, round(v, 1)) for k, v in ln.most_common(12)])
print('vias top', vi.most_common(12))
print('rf', [(n.split('/')[-1], round(ln[n], 3), vi[n]) for n in RF_NETS])
b.Save(sys.argv[2])
