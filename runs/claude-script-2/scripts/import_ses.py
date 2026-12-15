import sys, pcbnew
from common import *
src = sys.argv[1] if len(sys.argv) > 1 else OUT
dst = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "work", "routed.kicad_pcb")
b = pcbnew.LoadBoard(src)
assert pcbnew.ImportSpecctraSES(b, os.path.join(ROOT, "work", "c1.ses"))
pcbnew.SaveBoard(dst, b)
t = list(b.GetTracks())
print("tracks", sum(1 for x in t if x.GetClass() == "PCB_TRACK"), "vias", sum(1 for x in t if x.GetClass() == "PCB_VIA"))
