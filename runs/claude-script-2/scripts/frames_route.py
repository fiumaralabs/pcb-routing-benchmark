"""Reconstructed routing/pour reveal from the final board (Freerouting only returns the end state)."""
import collections
import pcbnew
from common import *

FINAL = os.path.join(ROOT, "work", "FINAL.kicad_pcb")
TMP = os.path.join(ROOT, "work", "frame_tmp.kicad_pcb")


def unrouted(b):
    b.BuildConnectivity()
    return b.GetConnectivity().GetUnconnectedCount(True)


def main():
    final = pcbnew.LoadBoard(FINAL)
    b = pcbnew.LoadBoard(FINAL)
    gnd = b.FindNet("GND").GetNetCode()
    zones = [z for z in b.Zones()]
    for z in zones:
        b.Remove(z)
    items = list(b.GetTracks())
    for t in items:
        b.Remove(t)
    # router vias vs finish.py stitching: stitching = GND vias not touched by any GND track end
    ends = set()
    for t in items:
        if t.GetClass() == "PCB_TRACK" and t.GetNetCode() == gnd:
            ends.add((t.GetStart().x, t.GetStart().y)); ends.add((t.GetEnd().x, t.GetEnd().y))
    stitch = [t for t in items if t.GetClass() == "PCB_VIA" and t.GetNetCode() == gnd and (t.GetPosition().x, t.GetPosition().y) not in ends]
    rest = [t for t in items if t not in stitch]
    rf = [t for t in rest if t.IsLocked()]
    bynet = collections.OrderedDict()
    for t in sorted([t for t in rest if not t.IsLocked()], key=lambda t: (t.GetNetCode() == gnd, t.GetNetname())):
        bynet.setdefault(t.GetNetname(), []).append(t)
    vias = 0

    def snap(phase, step):
        pcbnew.SaveBoard(TMP, b)
        frame(TMP, phase, step, 78, vias, unrouted(b), reconstructed=True)

    for t in rf:
        b.Add(t)
    snap("route", "RF50 antenna lines (hand-routed)")
    nets = list(bynet.items())
    gnd_items = bynet.pop("GND", [])
    nets = list(bynet.items())
    for i in range(0, len(nets), 1):
        for name, ts in nets[i:i + 1]:
            for t in ts:
                b.Add(t)
                vias += t.GetClass() == "PCB_VIA"
        snap("route", "net " + nets[i][0].split("/")[-1])
    for k in range(0, len(gnd_items), max(1, len(gnd_items) // 6)):
        for t in gnd_items[k:k + max(1, len(gnd_items) // 6)]:
            b.Add(t)
            vias += t.GetClass() == "PCB_VIA"
        snap("route", "GND fan-out")
    for z in zones:
        b.Add(z)
        pcbnew.ZONE_FILLER(b).Fill(b.Zones())
        snap("pour", "GND pour " + z.GetZoneName())
    n = len(stitch)
    for k in range(0, n, max(1, n // 5)):
        for t in stitch[k:k + max(1, n // 5)]:
            b.Add(t)
            vias += 1
        pcbnew.ZONE_FILLER(b).Fill(b.Zones())
        snap("pour", "GND stitching / RF fence / exposed-pad vias")


if __name__ == "__main__":
    main()
