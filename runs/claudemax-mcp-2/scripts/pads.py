# read-only: pad geometry relative to footprint origin
import sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1])
MM = 1e6
refs = sys.argv[2].split(",")
for fp in b.GetFootprints():
    if fp.GetReference() not in refs: continue
    o = fp.GetPosition()
    print("==", fp.GetReference(), fp.GetFPIDAsString())
    for p in sorted(fp.Pads(), key=lambda p: (p.GetNumber().zfill(4))):
        q = p.GetPosition(); s = p.GetSize(pcbnew.F_Cu) if hasattr(p,'GetSize') else None
        lay = ",".join(l for l in ["F.Cu","B.Cu"] if p.IsOnLayer(pcbnew.F_Cu if l=="F.Cu" else pcbnew.B_Cu))
        print("  %-4s %-40s rel=(%7.3f,%7.3f) size=%.3fx%.3f %s %s drill=%.3f" % (p.GetNumber(), p.GetNetname()[:40], (q.x-o.x)/MM, (q.y-o.y)/MM, s.x/MM, s.y/MM, lay, p.GetAttribute(), p.GetDrillSize().x/MM))
