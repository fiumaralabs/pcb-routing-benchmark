import pcbnew,sys,json
b=pcbnew.LoadBoard(sys.argv[1])
placed=sum(1 for f in b.GetFootprints() if 83<f.GetPosition().x/1e6<117 and 83<f.GetPosition().y/1e6<117)
vias=sum(1 for t in b.GetTracks() if t.Type()==pcbnew.PCB_VIA_T)
b.BuildConnectivity()
un=b.GetConnectivity().GetUnconnectedCount(False)
print(json.dumps({"placed":placed,"vias":vias,"unrouted":un}))
