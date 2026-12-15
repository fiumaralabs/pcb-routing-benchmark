import pcbnew, sys, collections
b = pcbnew.LoadBoard(sys.argv[1])
nets = collections.defaultdict(list)
for fp in b.GetFootprints():
    for p in fp.Pads():
        if p.GetNetname():
            nets[p.GetNetname()].append(f"{fp.GetReference()}.{p.GetNumber()}")
for n in sorted(nets, key=lambda n: -len(nets[n])):
    v = sorted(set(nets[n]))
    print(f"{n:45s} [{len(nets[n])}] {' '.join(v) if len(v)<40 else ' '.join(v[:40])+' ...'}")
