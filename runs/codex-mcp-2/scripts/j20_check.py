import pcbnew as p,collections
b=p.LoadBoard('out/c1.kicad_pcb');f=next(f for f in b.GetFootprints() if f.GetReference()=='J20')
for z in f.Pads(): print(z.GetNumber(),int(z.GetAttribute()),p.ToMM(z.GetPosition().x),p.ToMM(z.GetPosition().y),p.ToMM(z.GetDrillSize().x))
