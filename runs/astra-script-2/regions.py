from build import *
import math
b=k.LoadBoard(str(out))
vias=[(local(t.GetPosition()), t.GetNetname().split('/')[-1]) for t in b.GetTracks() if isinstance(t,k.PCB_VIA)]
for z in b.Zones():
    nm=z.GetNetname()
    layer=z.GetLayer()
    if not z.HasFilledPolysForLayer(layer):continue
    polys=z.GetFilledPolysList(layer)
    print(z.GetZoneName(),polys.OutlineCount(),round(z.GetFilledArea()/1.e12,3))
    if layer!=0 or nm!='GND':continue
    gp={p:(x,y) for p,(x,y,net,w,h,l,s) in pads.items() if net=='GND' and l!=5}
    used=set()
    for i in range(polys.OutlineCount()):
        pl=[p for p,xy in gp.items() if polys.Contains(at(*xy),i)]
        used.update(pl)
        vl=[xy for xy,n in vias if n=='GND' and polys.Contains(at(*xy),i)]
        if len(pl) and not vl and not any(p.startswith('J20') for p in pl): print('gnd island?',i,pl)
    print('pads outside fill:',set(gp)-used)
