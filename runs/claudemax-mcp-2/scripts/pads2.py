# read-only: compact pad table relative to footprint origin
import sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); MM=1e6
showgnd = len(sys.argv) > 3
for fp in b.GetFootprints():
    if fp.GetReference() not in sys.argv[2].split(","): continue
    o = fp.GetPosition(); print("==", fp.GetReference())
    rows=[]
    for p in fp.Pads():
        n = p.GetNetname()
        if (n == "GND" and not showgnd): continue
        q=p.GetPosition(); s=p.GetSize(pcbnew.F_Cu)
        n = n.split("/")[-1].replace("unconnected-","nc:")[:22]
        rows.append("%s:%s(%.2f,%.2f)[%.2fx%.2f]" % (p.GetNumber(), n, (q.x-o.x)/MM, (q.y-o.y)/MM, s.x/MM, s.y/MM))
    for i in range(0,len(rows),3): print("   " + "  ".join(r.ljust(55) for r in rows[i:i+3]))
