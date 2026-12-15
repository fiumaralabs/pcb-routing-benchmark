# read-only: dump nets -> pads
import sys, pcbnew, collections
b = pcbnew.LoadBoard(sys.argv[1])
nets = collections.defaultdict(list)
for fp in b.GetFootprints():
    for p in fp.Pads():
        if p.GetNetname():
            nets[p.GetNetname()].append("%s.%s" % (fp.GetReference(), p.GetNumber()))
for n in sorted(nets, key=lambda n: (-len(nets[n]), n)):
    nc = b.FindNet(n).GetNetClassName() if b.FindNet(n) else '?'
    print("%-45s %-8s %3d  %s" % (n, nc, len(nets[n]), " ".join(sorted(set(nets[n])))))
