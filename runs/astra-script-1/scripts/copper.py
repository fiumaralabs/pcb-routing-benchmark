from board import *
def rect(x,y,w,h):return [(x,y),(w,y),(w,h),(x,h)]
def zone(name,layer,net,priority=0,outline=None,gap=.125,thick=.125):
 z=k.ZONE(b)
 z.SetZoneName(name)
 z.SetLayer(layers[layer])
 if net:
  z.SetNet(nets[net]);z.SetAssignedPriority(priority)
  z.SetPadConnection(k.ZONE_CONNECTION_FULL);z.SetLocalClearance(mm(gap));z.SetMinThickness(mm(thick))
  z.SetIslandRemovalMode(k.ISLAND_REMOVAL_MODE_ALWAYS)
 else:
  z.SetIsRuleArea(True);z.SetDoNotAllowZoneFills(True)
  z.SetDoNotAllowTracks(False);z.SetDoNotAllowVias(False);z.SetDoNotAllowPads(False);z.SetDoNotAllowFootprints(False)
 z.AddPolygon(k.VECTOR_VECTOR2I([point(x,y) for x,y in (outline or rect(0,0,33,31))]))
 b.Add(z)
 return z
def ruleareas():
 # C40 has a single same-side path to the QFN, C41 has its own plated through return to layer six.
 zone('Pin 32 to EP only',0,None,outline=[(26.42,9.91),(27.35,9.91),(27.35,12.25),(27.04,12.25),(27.04,11.10),(26.42,10.48)])
 zone('C41 dedicated bottom via',0,None,outline=rect(25.71,6.93,26.50,8.52))
 for l in [1,2,3,4]:zone('C41 isolation L%d'%(l+1),l,None,outline=rect(25.78,6.95,26.48,7.65))
def plane1():zone('RF reference',1,'GND',gap=.13,thick=.13)
def plane2():
 zone('Host 1V8',2,'VDD_HOST_1V8',gap=.16,thick=.18)
 zone('Input distribution',2,'VIN',1,[(0,12.15),(5.15,12.15),(5.95,12.95),(5.95,18.75),(3.50,21.20),(3.5,26.94),(1.88,26.94),(1.88,20.0),(0,20.0)],.19,.20)
def gnd3():zone('Signal layer 3 ground',3,'GND',gap=.17,thick=.17)
def gnd4():zone('Signal layer 4 ground',4,'GND',gap=.17,thick=.17)
def plane5():zone('Lower reference and carrier',5,'GND',gap=.13,thick=.13)
def vin():
 zone('VIN local bus',0,'VIN',2,[(0,13.0),(1.1,13.0),(1.6,12.50),(3.56,12.5),(4.27,13.21),(4.27,15.86),(4.6,16.19),(5.53,16.19),(5.53,18.02),(4.53,18.02),(4.28,18.27),(4.28,19.0),(3.61,19.67),(3.61,21.12),(1.80,21.12),(1.80,19.91),(2.73,18.98),(2.73,14.62),(1.88,14.62),(1.15,15.35),(0,15.35)],.15,.18)
def powerout():
 zone('1V8 output node',0,'VDD_HOST_1V8',2,[(8.42,23.60),(9.49,23.60),(9.74,23.85),(9.74,24.51),(10.69,25.46),(10.69,28.22),(10.01,28.90),(8.88,28.90),(8.88,26.0),(8.42,25.54)],.14,.18)
def top():zone('Top ground with RF50 clearance',0,'GND',gap=.13,thick=.12)
pours=[plane1,plane2,gnd3,gnd4,plane5,vin,powerout,top]
def fill():
 b.BuildConnectivity()
 k.ZONE_FILLER(b).Fill(b.Zones())
 b.BuildConnectivity()
def addall():
 ruleareas()
 for func in pours:func()
 fill()
