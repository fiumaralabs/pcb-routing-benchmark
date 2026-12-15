import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1])
bb = b.GetBoardEdgesBoundingBox()
inside = 0
for fp in b.GetFootprints():
    p = fp.GetPosition()
    if 80e6 < p.x < 120e6 and 80e6 < p.y < 120e6: inside += 1
vias = sum(1 for t in b.GetTracks() if t.GetClass() == "PCB_VIA")
b.BuildConnectivity()
unr = b.GetConnectivity().GetUnconnectedCount(False)
print(f'"placed": {inside}, "vias": {vias}, "unrouted": {unr}', end="")
