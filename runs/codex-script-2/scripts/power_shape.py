import pcbnew as p
b=p.LoadBoard('out/c1.kicad_pcb')
for z in b.Zones():
 if z.GetLayer()==p.In3_Cu and z.GetNetname()=='VDD_HOST_1V8':
  o=z.Outline();o.RemoveAllContours();o.NewOutline()
  for x,y in [(0,0),(33,0),(33,31),(0,31),(0,21.2),(3.6,21.2),(3.6,29.2),(8.2,29.2),(8.2,7.8),(0,7.8)]:o.Append(p.FromMM(x),p.FromMM(y))
p.ZONE_FILLER(b).Fill(b.Zones());p.SaveBoard('out/c1.kicad_pcb',b);p.SaveBoard('checkpoints/planes-prerouted.kicad_pcb',b)
