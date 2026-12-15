import pcbnew as k
b=k.LoadBoard('out/c1.kicad_pcb')
opts=sorted(f.GetReference() for f in b.GetFootprints() if f.IsDNP())
print(len(opts),opts,flush=True)
assert len(opts)==13
for f in b.GetFootprints():f.SetDNP(False)
assert k.SaveBoard('tmp/fit/c1.kicad_pcb',b)
