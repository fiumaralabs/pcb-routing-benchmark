"""usage: pw.py board.kicad_pcb -> length/width/layers of the power + switch nets (check only)"""
import collections, sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); L = collections.defaultdict(float); W = collections.defaultdict(set); Y = collections.defaultdict(set)
for t in b.GetTracks():
    n = t.GetNetname()
    if t.GetClass() == "PCB_TRACK" and any(k in n for k in ("VIN", "VDD", "SW", "VBAT", "3V", "1V8")):
        L[n] += pcbnew.ToMM(t.GetLength()); W[n].add(pcbnew.ToMM(t.GetWidth())); Y[n].add(t.GetLayerName())
for n in sorted(L, key=L.get, reverse=True)[:8]: print(" PWR", n, round(L[n], 1), sorted(W[n]), sorted(Y[n]))
fp = {f.GetReference(): f.GetPosition() for f in b.GetFootprints()}
d = lambda a, c: round(pcbnew.ToMM(int(((fp[a].x - fp[c].x) ** 2 + (fp[a].y - fp[c].y) ** 2) ** 0.5)), 1)
print(" DIST U1-L1", d("U1", "L1"), "U3-J1", d("U3", "J1"), "U5-J2", d("U5", "J2"), "U10-J10", d("U10", "J10"))
