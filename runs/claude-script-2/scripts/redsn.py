"""Export DSN from an already-routed board (planes kept) for a completion pass."""
import sys, re, pcbnew
from common import *
b = pcbnew.LoadBoard(sys.argv[1])
dsn = sys.argv[2]
assert pcbnew.ExportSpecctraDSN(b, dsn)
s = open(dsn).read()
for L in ("In1.Cu", "B.Cu"):
    s = s.replace(f"(layer {L}\n      (type signal)", f"(layer {L}\n      (type power)")
s = re.sub(r"(class Power,Default.*?\(width )500", r"\g<1>300", s, flags=re.S)
open(dsn, "w").write(s)
print("ok", s.count("(wire "), "wires", s.count("(via "), "vias")
