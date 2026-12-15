import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *
b = pcbnew.LoadBoard(PCB)
nets = b.GetNetsByName()
for z in list(b.Zones()): b.Remove(z)
def zone(net, layer, pts, prio=0, clear=0.1):
    z = pcbnew.ZONE(b); z.SetLayer(layer); z.SetNet(nets[net])
    o = z.Outline(); o.NewOutline()
    for x, y in pts: o.Append(mm(OX + x), mm(OY + y))
    z.SetAssignedPriority(prio); z.SetLocalClearance(mm(clear)); z.SetMinThickness(mm(0.1))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
    z.SetThermalReliefGap(mm(0.15)); z.SetThermalReliefSpokeWidth(mm(0.2))
    b.Add(z); return z
RECT = [(-16.5, -15.5), (16.5, -15.5), (16.5, 15.5), (-16.5, 15.5)]
b.SetLayerType(pcbnew.In1_Cu, pcbnew.LT_POWER)
b.SetLayerType(pcbnew.In4_Cu, pcbnew.LT_POWER)
zone('GND', pcbnew.In1_Cu, RECT)
zone('VIN', pcbnew.In4_Cu, [(-16.5, -15.5), (-8.6, -15.5), (-8.6, -3.2), (-12.2, -3.2), (-12.2, 15.5), (-16.5, 15.5)])
zone('VDD_HOST_1V8', pcbnew.In4_Cu, [(-8.2, -15.5), (16.5, -15.5), (16.5, 15.5), (-11.8, 15.5), (-11.8, -2.8), (-8.2, -2.8)])
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
frame(b, 'pour', 'In1 GND plane, In4 VIN/1V8 split')
