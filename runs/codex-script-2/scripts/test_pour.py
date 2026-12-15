import pcbnew as p
b=p.LoadBoard('out/c1.kicad_pcb')
z=p.ZONE(b);z.SetLayer(p.F_Cu);z.SetNetCode(b.FindNet('GND').GetNetCode());z.SetLocalClearance(p.FromMM(.15));z.SetPadConnection(p.ZONE_CONNECTION_FULL);z.SetMinThickness(p.FromMM(.1));o=z.Outline();o.NewOutline()
for x,y in [(0,0),(33,0),(33,31),(0,31)]:o.Append(p.FromMM(x),p.FromMM(y))
b.Add(z);p.ZONE_FILLER(b).Fill(b.Zones());p.SaveBoard('checkpoints/test-pour.kicad_pcb',b)
