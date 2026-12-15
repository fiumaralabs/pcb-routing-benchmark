# which GND pads are NOT connected to the biggest GND cluster (check only)
import pcbnew, sys, collections
b = pcbnew.LoadBoard(sys.argv[1]); b.BuildConnectivity(); cn = b.GetConnectivity()
gnd = b.FindNet("GND")
pads = [p for fp in b.GetFootprints() for p in fp.Pads() if p.GetNetCode() == gnd.GetNetCode()]
zs = [z for z in b.Zones() if not z.GetIsRuleArea() and z.GetNetCode() == gnd.GetNetCode()]
bad = collections.Counter()
for p in pads:
    its = cn.GetConnectedItems(p, [pcbnew.PCB_ZONE_T, pcbnew.PCB_TRACE_T, pcbnew.PCB_VIA_T, pcbnew.PCB_PAD_T])
    if not any(i.Type() == pcbnew.PCB_ZONE_T for i in its): bad[p.GetParentFootprint().GetReference()] += 1
print("GND pads", len(pads), "zones", len(zs), "pads not touching any GND zone:", sum(bad.values()), dict(bad))
print("unconnected", cn.GetUnconnectedCount(False))
