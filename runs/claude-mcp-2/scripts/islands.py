import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1])
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
b.BuildConnectivity(); c=b.GetConnectivity()
code=b.FindNet('GND').GetNetCode()
# report filled polygons of GND zones on F.Cu, and which pads each touches
for z in b.Zones():
    if z.GetNetCode()!=code: continue
    for L in z.GetLayerSet().Seq():
        poly=z.GetFilledPolysList(L)
        for i in range(poly.OutlineCount()):
            o=poly.Outline(i); bb=o.BBox()
            pads=[]
            for f in b.GetFootprints():
                for p in f.Pads():
                    if p.GetNetCode()==code and p.IsOnLayer(L) and o.PointInside(p.GetPosition()):
                        pads.append(f.GetReference()+'.'+p.GetNumber())
            vias=[t for t in b.GetTracks() if t.GetNetCode()==code and o.PointInside(t.GetStart())]
            area=o.Area()/1e12
            if len(vias)==0 and not any(x.startswith('J20') for x in pads):
                print(b.GetLayerName(L), f"area={area:.3f} bbox=({bb.GetX()/1e6:.2f},{bb.GetY()/1e6:.2f})+({bb.GetWidth()/1e6:.2f}x{bb.GetHeight()/1e6:.2f})", pads[:8])
