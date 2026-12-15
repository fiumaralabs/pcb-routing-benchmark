import sys, pcbnew, collections
b = pcbnew.LoadBoard(sys.argv[1])
mm = pcbnew.ToMM
nets = collections.defaultdict(list)
for fp in b.GetFootprints():
    for pad in fp.Pads():
        nets[pad.GetNetname()].append(f"{fp.GetReference()}.{pad.GetNumber()}")
for n in sorted(nets, key=lambda n: (-len(nets[n]), n)):
    cls = b.FindNet(n).GetNetClassName() if n and b.FindNet(n) else ''
    pads = nets[n]
    s = ' '.join(sorted(pads)) if len(pads) < 40 else f"{len(pads)} pads: " + ' '.join(sorted(pads))
    print(f"NET '{n}' [{cls}] ({len(pads)}): {s}")
