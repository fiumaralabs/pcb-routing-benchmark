import pcbnew, sys, collections
b = pcbnew.LoadBoard(sys.argv[1])
nets = collections.defaultdict(list)
for fp in b.GetFootprints():
    for p in fp.Pads():
        if p.GetNumber() and p.GetNetname() and not p.GetNetname().startswith('unconnected'):
            nets[p.GetNetname()].append(f"{fp.GetReference()}.{p.GetNumber()}")
for n in sorted(nets, key=lambda n: -len(nets[n])):
    s = sorted(set(nets[n]))
    if n == 'GND':
        print(n, len(s), 'pads'); continue
    print(f"{n:45s} {' '.join(s)}")
