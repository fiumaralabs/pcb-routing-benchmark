# One reconstructed frame per process (pcbnew is unstable with repeated LoadBoard). Scratch copies only.
import pcbnew, subprocess, json, os, time, sys
SRC = "out/c1.kicad_pcb"; T0 = int(open(".t0").read())
k, nz, n, step, phase = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5]
order = json.load(open("scratch/rev/order.json"))
ZS = [["In1.Cu", "GND"], ["In3.Cu", "VIN"], ["In3.Cu", "VDD_HOST_1V8"], ["B.Cu", "GND"], ["F.Cu", "GND"]]
b = pcbnew.LoadBoard(SRC)
keep = set(order[:k])
zl = [(z, [b.GetLayerName(z.GetLayer()), z.GetNetname()]) for z in list(b.Zones())]
for z, ln in zl:
    if ln not in ZS[:nz]: b.Remove(z)
allt = list(b.GetTracks())
vias = sum(1 for t in allt if t.GetClass() == "PCB_VIA" and t.m_Uuid.AsString() in keep)
for t in allt:
    if t.m_Uuid.AsString() not in keep: b.Remove(t)
p = "scratch/rev/f.kicad_pcb"; b.Save(p)
b2 = pcbnew.LoadBoard(p); b2.BuildConnectivity(); unr = b2.GetConnectivity().GetUnconnectedCount(False)
f = "frames/%04d.svg" % n
subprocess.run(["kicad-cli", "pcb", "export", "svg", "--layers", "F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Silkscreen,Edge.Cuts,F.Fab", "--mode-single", "--fit-page-to-board", "--exclude-drawing-sheet", "-o", f, p], capture_output=True)
with open("frames/log.jsonl", "a") as fh:
    fh.write(json.dumps({"frame": n, "t": int(time.time()) - T0, "phase": phase, "step": step, "placed": 78, "vias": vias, "unrouted": unr, "reconstructed": True}) + "\n")
