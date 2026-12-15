import sys
sys.path.insert(0, '/benchmark/runs/claudemax-script-2/scripts')
from common import *
src, ses, dst = sys.argv[1:4]
b = pcbnew.LoadBoard(src)
ok = pcbnew.ImportSpecctraSES(b, ses)
print('import', ok)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
tr = [t for t in b.GetTracks()]
print('tracks', sum(1 for t in tr if t.Type() == pcbnew.PCB_TRACE_T), 'vias', sum(1 for t in tr if t.Type() == pcbnew.PCB_VIA_T))
pcbnew.SaveBoard(dst, b)
