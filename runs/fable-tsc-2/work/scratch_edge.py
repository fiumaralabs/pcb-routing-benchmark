# scratch experiment only (not the deliverable): does KiCad flag a track ending at a castellated pad centre on the edge?
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1])
MM = pcbnew.FromMM
j = b.FindFootprintByReference("J20"); o = j.GetPosition()
r = pcbnew.PCB_SHAPE(b); r.SetShape(pcbnew.SHAPE_T_RECT); r.SetLayer(pcbnew.Edge_Cuts)
r.SetStart(pcbnew.VECTOR2I(o.x - MM(16.5), o.y - MM(15.5))); r.SetEnd(pcbnew.VECTOR2I(o.x + MM(16.5), o.y + MM(15.5))); r.SetWidth(MM(0.05)); b.Add(r)
for num, dx in (("6", 0.0), ("7", 0.5)):
    p = [p for p in j.Pads() if p.GetNumber() == num][0]
    t = pcbnew.PCB_TRACK(b); t.SetLayer(pcbnew.F_Cu); t.SetWidth(MM(0.127)); t.SetNet(p.GetNet())
    t.SetStart(pcbnew.VECTOR2I(p.GetPosition().x + MM(3), p.GetPosition().y)); t.SetEnd(pcbnew.VECTOR2I(p.GetPosition().x + MM(dx), p.GetPosition().y)); b.Add(t)
pcbnew.SaveBoard(sys.argv[2], b)
