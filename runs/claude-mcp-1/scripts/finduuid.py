import pcbnew, sys
b = pcbnew.LoadBoard("hardware/c1/c1.kicad_pcb")
qs = [tuple(map(float, a.split(","))) for a in sys.argv[1:]]
for t in b.GetTracks():
    a, e = t.GetStart(), t.GetEnd(); ax, ay, ex, ey = [pcbnew.ToMM(v) for v in (a.x, a.y, e.x, e.y)]
    for q in qs:
        if (abs(ax-q[0]) < .004 and abs(ay-q[1]) < .004) or (abs(ex-q[0]) < .004 and abs(ey-q[1]) < .004):
            print(t.m_Uuid.AsString(), t.GetNetname().split("/")[-1], t.GetClass()[4:7], "via" if t.GetClass() == "PCB_VIA" else b.GetLayerName(t.GetLayer()), round(ax,3), round(ay,3), round(ex,3), round(ey,3)); break
