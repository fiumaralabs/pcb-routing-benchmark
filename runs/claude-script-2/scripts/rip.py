"""Rip up listed nets and export a completion DSN with 0.35 mm router via pads. rip.py in.kicad_pcb nets.txt out.kicad_pcb out.dsn"""
import sys, re, pcbnew
from common import *
b = pcbnew.LoadBoard(sys.argv[1])
nets = set(open(sys.argv[2]).read().split("\n")) - {""}
n = 0
for t in list(b.GetTracks()):
    if t.GetNetname() in nets and not t.IsLocked():
        b.Delete(t); n += 1
pcbnew.SaveBoard(sys.argv[3], b)
assert pcbnew.ExportSpecctraDSN(b, sys.argv[4])
s = open(sys.argv[4]).read()
for L in ("In1.Cu", "B.Cu"):
    s = s.replace(f"(layer {L}\n      (type signal)", f"(layer {L}\n      (type power)")
s = re.sub(r"(class Power,Default.*?\(width )500", r"\g<1>300", s, flags=re.S)
if "--v35" in sys.argv:
    i = s.index('(padstack "Via[0-5]_300:150_um"'); j = s.index("(attach", i)
    s = s[:i] + s[i:j].replace(" 300))", " 350))") + s[j:]
open(sys.argv[4], "w").write(s)
print("ripped", n, "items of", len(nets), "nets")
