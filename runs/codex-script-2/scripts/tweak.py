import pcbnew as p
b=p.LoadBoard('out/c1.kicad_pcb')
f=next(f for f in b.GetFootprints() if f.GetReference()=='C37');f.SetPosition(p.VECTOR2I(p.FromMM(25.4),p.FromMM(20.05)))
p.SaveBoard('out/c1.kicad_pcb',b)
