import pcbnew as p,json,sys
b=p.LoadBoard(sys.argv[1]);b.BuildConnectivity()
print(json.dumps({'placed':sum(0<=p.ToMM(f.GetPosition().x)<=33 and 0<=p.ToMM(f.GetPosition().y)<=31 for f in b.GetFootprints()),'vias':sum(isinstance(t,p.PCB_VIA) for t in b.GetTracks()),'unrouted':b.GetConnectivity().GetUnconnectedCount(False)}))
