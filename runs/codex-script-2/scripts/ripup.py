import pcbnew as p,sys
b=p.LoadBoard('out/c1.kicad_pcb');nets=sys.argv[1:]
for t in list(b.GetTracks()):
 if t.GetNetname() in nets:b.Delete(t)
p.ZONE_FILLER(b).Fill(b.Zones());p.SaveBoard('out/c1.kicad_pcb',b)
