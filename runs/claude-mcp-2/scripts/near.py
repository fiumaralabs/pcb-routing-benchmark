import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); x0,y0,x1,y1=map(float,sys.argv[2:6])
inb=lambda x,y: x0<=x<=x1 and y0<=y<=y1
for t in b.GetTracks():
    s,e=t.GetStart(),t.GetEnd()
    if inb(s.x/1e6,s.y/1e6) or inb(e.x/1e6,e.y/1e6):
        k='VIA' if t.Type()==pcbnew.PCB_VIA_T else t.GetLayerName()
        print(f"{k:6s} {t.GetNetname()[-22:]:22s} ({s.x/1e6:.2f},{s.y/1e6:.2f})->({e.x/1e6:.2f},{e.y/1e6:.2f}) w{t.GetWidth()/1e6:.3f}")
