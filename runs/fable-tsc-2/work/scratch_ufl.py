"""Scratch experiment (not a deliverable): does a F.Cu GND zone connect the U.FL GND pads whose edges sit on the footprint keepout boundary?"""
import sys, json
import pcbnew
MM = pcbnew.FromMM
b = pcbnew.LoadBoard(sys.argv[1])
fps = {f.GetReference(): f for f in b.GetFootprints()}
fps["J1"].SetPosition(pcbnew.VECTOR2I(MM(300), MM(100)))
fps["J2"].SetPosition(pcbnew.VECTOR2I(MM(308), MM(100)))
r = pcbnew.PCB_SHAPE(b); r.SetShape(pcbnew.SHAPE_T_RECT); r.SetStart(pcbnew.VECTOR2I(MM(294), MM(94))); r.SetEnd(pcbnew.VECTOR2I(MM(314), MM(106))); r.SetLayer(pcbnew.Edge_Cuts); r.SetWidth(MM(0.05)); b.Add(r)
z = pcbnew.ZONE(b); z.SetLayer(pcbnew.F_Cu); z.SetNet(b.FindNet("GND"))
o = z.Outline(); o.NewOutline()
for x, y in ((294, 94), (314, 94), (314, 106), (294, 106)): o.Append(MM(x), MM(y))
z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL); z.SetMinThickness(MM(0.15)); b.Add(z)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(sys.argv[2], b)
