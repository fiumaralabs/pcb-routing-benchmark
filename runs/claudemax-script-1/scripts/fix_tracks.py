# Track surgery in its own process (board.Remove() corrupts SWIG type info for later calls).
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from common import *
src, dst = sys.argv[1], sys.argv[2]
b = load(src)
TOMM = pcbnew.ToMM
F = pcbnew.F_Cu
# 3b. GPIO4 entry into castellation 35: replace Freerouting's zig-zag with a clean entry
def seg(net, pts, w=0.127, layer=F):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(b); t.SetStart(P(x0, y0)); t.SetEnd(P(x1, y1)); t.SetWidth(mm(w))
        t.SetLayer(layer); t.SetNet(b.FindNet(net)); b.Add(t)
n4 = "/Carrier pads/GPIO4"
for t in list(b.GetTracks()):
    if t.GetNetname() == n4 and t.Type() == pcbnew.PCB_TRACE_T and t.GetLayer() == F:
        sx, sy = TOMM(t.GetStart().x) - OX, TOMM(t.GetStart().y) - OY
        ex, ey = TOMM(t.GetEnd().x) - OX, TOMM(t.GetEnd().y) - OY
        if min(sy, ey) > -0.32 and max(sx, ex) > 15.3:
            b.Remove(t)
seg(n4, [(15.335, -0.311), (15.95, 0.304)])   # 45 deg into pad 35, parallel to UART_TX, clear of pad 36
save(b, dst)
