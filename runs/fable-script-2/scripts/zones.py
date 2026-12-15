# usage: zones.py <in.kicad_pcb> <out.kicad_pcb>  -- add GND pours (F/In1/In2/In4/B) + 1V8 plane (In3), fill
import pcbnew, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

def zone(b, netname, layers, pts, prio=0, clr=0.15, name="", minw=0.2):
    z = pcbnew.ZONE(b); z.SetNet(net(b, netname)); ls = pcbnew.LSET()
    for l in layers: ls.AddLayer(L[l])
    z.SetLayerSet(ls); z.SetAssignedPriority(prio); z.SetLocalClearance(mm(clr)); z.SetMinThickness(mm(minw))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL); z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    z.SetZoneName(name)
    ol = z.Outline(); ol.NewOutline()
    for x, y in pts: ol.Append(P(x, y).x, P(x, y).y)
    b.Add(z); return z

RECT = [(-16.5, -15.5), (16.5, -15.5), (16.5, 15.5), (-16.5, 15.5)]
def add_zones(b):
    zone(b, "GND", ["F.Cu"], RECT, prio=0, clr=0.15, name="GND_F")
    zone(b, "GND", ["In1.Cu"], RECT, prio=0, clr=0.15, name="GND_REF")
    zone(b, "GND", ["In2.Cu", "In4.Cu", "B.Cu"], RECT, prio=0, clr=0.15, name="GND_FILL")
    zone(b, "VDD_HOST_1V8", ["In3.Cu"], RECT, prio=0, clr=0.15, name="1V8")

def fill(b):
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())

if __name__ == "__main__":
    b = pcbnew.LoadBoard(sys.argv[1])
    add_zones(b); fill(b)
    pcbnew.SaveBoard(sys.argv[2], b)
