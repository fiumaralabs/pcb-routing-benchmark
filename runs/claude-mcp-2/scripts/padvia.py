import sys,math
sys.argv=[sys.argv[0],sys.argv[1]]+[]
exec(open('scripts/viaspots.py').read().split("for z in b.Zones():")[0])
import pcbnew
targets=[('C44','2'),('C37','2'),('U10','F1'),('C43','2'),('C33','2')]
for ref,num in targets:
    f=b.FindFootprintByReference(ref); p=[q for q in f.Pads() if q.GetNumber()==num][0]
    cx,cy=p.GetPosition().x/1e6,p.GetPosition().y/1e6; best=None
    for dx in [i*0.01 for i in range(-35,36)]:
        for dy in [i*0.01 for i in range(-35,36)]:
            m=margin(cx+dx,cy+dy)
            if best is None or m>best[0]: best=(round(m,3),round(cx+dx,3),round(cy+dy,3))
    print(ref,num,(cx,cy),'center m=',round(margin(cx,cy),3),'best',best)
