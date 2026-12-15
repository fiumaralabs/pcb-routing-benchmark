# Reconstructed routing reveal from the final board. Writes scratch copies only; out/ is untouched.
import pcbnew, subprocess, json, os, time, sys
SRC = "out/c1.kicad_pcb"; T0 = int(open(".t0").read())
b0 = pcbnew.LoadBoard(SRC)
RF = {"/Modem and SIM/LTE_ANT", "/GNSS/GNSS_ANT", "/Host and flash/HOST_RF", "/Host and flash/RF_MATCH1", "/Host and flash/RF_MATCH2", "/Host and flash/BLE_UFL"}
items = list(b0.GetTracks())
def key(t):
    n = t.GetNetname(); c = t.GetPosition()
    return (0 if n in RF else (2 if n == "GND" and t.GetClass() == "PCB_VIA" else 1), pcbnew.ToMM(c.x))
order = [t.m_Uuid.AsString() for t in sorted(items, key=key)]
N = len(order); STEPS = int(sys.argv[1]) if len(sys.argv) > 1 else 120
os.makedirs("scratch/rev", exist_ok=True)
start = len([f for f in os.listdir("frames") if f.endswith(".svg")])
def frame(keep, zones_keep, step, phase):
    global start
    b = pcbnew.LoadBoard(SRC)
    zl = [(z, b.GetLayerName(z.GetLayer()), z.GetNetname()) for z in [b.GetArea(i) for i in range(b.GetAreaCount())]]
    for t in list(b.GetTracks()):
        if t.m_Uuid.AsString() not in keep: b.Remove(t)
    for z, l, n in zl:
        if (l, n) not in zones_keep: b.Remove(z)
    p = "scratch/rev/f.kicad_pcb"; b.Save(p)
    start += 1; f = "frames/%04d.svg" % start
    subprocess.run(["kicad-cli", "pcb", "export", "svg", "--layers", "F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Silkscreen,Edge.Cuts,F.Fab", "--mode-single", "--fit-page-to-board", "--exclude-drawing-sheet", "-o", f, p], capture_output=True)
    vias = sum(1 for t in b.GetTracks() if t.GetClass() == "PCB_VIA")
    b.BuildConnectivity(); unr = b.GetConnectivity().GetUnconnectedCount(False)
    with open("frames/log.jsonl", "a") as fh:
        fh.write(json.dumps({"frame": start, "t": int(time.time()) - T0, "phase": phase, "step": step, "placed": 78, "vias": vias, "unrouted": unr, "reconstructed": True}) + "\n")
for i in range(1, STEPS + 1):
    k = round(N * i / STEPS)
    frame(set(order[:k]), set(), f"reveal routing {k}/{N} items", "route")
zs = [("In1.Cu", "GND"), ("In3.Cu", "VIN"), ("In3.Cu", "VDD_HOST_1V8"), ("B.Cu", "GND"), ("F.Cu", "GND")]
for j in range(1, len(zs) + 1):
    frame(set(order), set(zs[:j]), f"reveal pour {zs[j-1][0]} {zs[j-1][1]}", "pour")
print("frames up to", start)
