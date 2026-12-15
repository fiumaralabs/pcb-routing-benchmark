# Reconstruct a per-net reveal of Freerouting pass 3 for the frame reel (read-only: works on temp copies only).
import sys, os, json, subprocess, pcbnew
T = "/tmp/cm2reveal"; MM = 1e6; G = int(sys.argv[1]) if len(sys.argv) > 1 else 110
KC = "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"
pre = pcbnew.LoadBoard(T + "/pre3.kicad_pcb")
def sig(t, b):
    if t.Type() == pcbnew.PCB_VIA_T:
        p = t.GetPosition(); return ("v", round(p.x / 1e4), round(p.y / 1e4), t.GetNetname())
    s, e = t.GetStart(), t.GetEnd()
    return ("t", b.GetLayerName(t.GetLayer()), round(s.x / 1e4), round(s.y / 1e4), round(e.x / 1e4), round(e.y / 1e4), t.GetNetname())
pre_sigs = {sig(t, pre) for t in pre.GetTracks()}
post = pcbnew.LoadBoard(T + "/post3.kicad_pcb")
new = [t for t in post.GetTracks() if sig(t, post) not in pre_sigs]
bynet = {}
for t in new: bynet.setdefault(t.GetNetname(), []).append(t)
def cy(items): return sum((i.GetPosition().y if i.Type() == pcbnew.PCB_VIA_T else (i.GetStart().y + i.GetEnd().y) / 2) for i in items) / len(items)
groups = [(n, its) for n, its in bynet.items()]
groups.sort(key=lambda g: cy(g[1]))
# split the biggest groups until we reach G groups
while len(groups) < G:
    k = max(range(len(groups)), key=lambda i: len(groups[i][1]))
    n, its = groups[k]
    if len(its) < 2: break
    its = sorted(its, key=lambda i: (i.GetPosition().y if i.Type() == pcbnew.PCB_VIA_T else i.GetStart().y))
    h = len(its) // 2; groups[k:k + 1] = [(n, its[:h]), (n, its[h:])]
groups.sort(key=lambda g: cy(g[1]))
print("new items", len(new), "nets", len(bynet), "groups", len(groups), file=sys.stderr)
out = []
for gi in range(len(groups) - 1, -1, -1):
    path = T + "/state_%03d.kicad_pcb" % (gi + 1); pcbnew.SaveBoard(path, post)
    svg = T + "/r_%03d.svg" % (gi + 1)
    subprocess.run([KC, "pcb", "export", "svg", "--layers", "F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Silkscreen,Edge.Cuts,F.Fab", "--mode-single",
                    "--fit-page-to-board", "--exclude-drawing-sheet", "-o", svg, path], capture_output=True)
    post.BuildConnectivity()
    vias = sum(1 for t in post.GetTracks() if t.Type() == pcbnew.PCB_VIA_T)
    out.append(dict(idx=gi + 1, net=groups[gi][0], n=len(groups[gi][1]), vias=vias, unrouted=post.GetConnectivity().GetUnconnectedCount(False)))
    for t in groups[gi][1]: post.Remove(t)
    os.remove(path)
json.dump(sorted(out, key=lambda d: d["idx"]), open(T + "/reveal.json", "w"))
print("done", len(out), file=sys.stderr)
