# read-only: print pad positions/sizes: pp.py REF.PAD ...
import sys, pcbnew
b = pcbnew.LoadBoard("/benchmark/runs/claudemax-mcp-2/out/c1.kicad_pcb"); MM=1e6
for q in sys.argv[1:]:
    r, n = q.split(".", 1); fp = b.FindFootprintByReference(r)
    for p in fp.Pads():
        if p.GetNumber() == n:
            bb = p.GetBoundingBox()
            print("%-8s (%.3f, %.3f) bbox x[%.3f,%.3f] y[%.3f,%.3f] %s" % (q, p.GetPosition().x/MM, p.GetPosition().y/MM, bb.GetLeft()/MM, bb.GetRight()/MM, bb.GetTop()/MM, bb.GetBottom()/MM, p.GetNetname()))
