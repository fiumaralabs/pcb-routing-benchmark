"""prepped board + session -> board with copper (no GND pours yet) -> DSN for an incremental pass."""
import sys
sys.path.insert(0, '/benchmark/runs/claudemax-script-2/scripts')
from common import *
pre, ses, out_pcb, out_dsn = sys.argv[1:5]
b = pcbnew.LoadBoard(pre)
assert pcbnew.ImportSpecctraSES(b, ses)
for t in b.GetTracks():
    if t.Type() == pcbnew.PCB_TRACE_T and t.GetWidth() < MM(0.1):
        t.SetWidth(MM(0.1))
pcbnew.SaveBoard(out_pcb, b)
print(pcbnew.ExportSpecctraDSN(b, out_dsn))
