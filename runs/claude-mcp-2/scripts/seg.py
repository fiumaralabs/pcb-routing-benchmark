# list items on a layer whose geometry passes within d of a polyline; usage: seg.py board layer d x1 y1 x2 y2 ...
import pcbnew,sys,math
b=pcbnew.LoadBoard(sys.argv[1]); L=sys.argv[2]; d=float(sys.argv[3]); P=list(map(float,sys.argv[4:])); pts=list(zip(P[::2],P[1::2]))
def sd(p,a,c):
    ax,ay=a;cx,cy=c;px,py=p;dx,dy=cx-ax,cy-ay;l=dx*dx+dy*dy
    t=0 if l==0 else max(0,min(1,((px-ax)*dx+(py-ay)*dy)/l));return math.hypot(px-ax-t*dx,py-ay-t*dy)
def ss(a,b2,c,e):
    return min(sd(a,c,e),sd(b2,c,e),sd(c,a,b2),sd(e,a,b2)) if not inter(a,b2,c,e) else 0
def inter(p1,p2,p3,p4):
    def o(a,b,c): return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    return o(p1,p2,p3)*o(p1,p2,p4)<0 and o(p3,p4,p1)*o(p3,p4,p2)<0
lid=b.GetLayerID(L)
for t in b.GetTracks():
    isv=t.Type()==pcbnew.PCB_VIA_T
    if not isv and t.GetLayer()!=lid: continue
    s=(t.GetStart().x/1e6,t.GetStart().y/1e6); e=(t.GetEnd().x/1e6,t.GetEnd().y/1e6)
    m=min(ss(s,e,pts[i],pts[i+1]) for i in range(len(pts)-1))-t.GetWidth()/2e6
    if m<d: print('VIA' if isv else L, t.GetNetname(), s, e, round(m,3))
for f in b.GetFootprints():
    for p in f.Pads():
        if not p.IsOnLayer(lid): continue
        c=(p.GetPosition().x/1e6,p.GetPosition().y/1e6); r=max(p.GetSize().x,p.GetSize().y)/2e6
        m=min(sd(c,pts[i],pts[i+1]) for i in range(len(pts)-1))-r
        if m<d: print('PAD',f.GetReference(),p.GetNumber(),p.GetNetname(),c,round(m,3))
