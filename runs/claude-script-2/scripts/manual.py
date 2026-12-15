"""Hand fixes after routing. manual.py in out"""
import sys, pcbnew
from common import *
from preroute import track
b = pcbnew.LoadBoard(sys.argv[1])
gnd = b.FindNet("GND").GetNetCode()
c0 = P(6.925, 12.1)
for t in list(b.GetTracks()):          # router's GND fan-out under Q1 pad 2
    if t.GetNetCode() == gnd and (t.GetClass() == "PCB_VIA" and (t.GetPosition() - c0).EuclideanNorm() < mm(0.05)
                                  or t.GetClass() == "PCB_TRACK" and any(t.HitTest(P(6.9, y / 100), mm(0.12)) for y in range(1170, 1262, 4))):
        b.Delete(t)
p = b.FindFootprintByReference("Q1").FindPadByNumber("2")
track(b, p.GetPosition(), P(6.9, 12.626), p.GetNet(), 0.127, locked=False)
pcbnew.SaveBoard(sys.argv[2], b)
