import pcbnew,sys,math
b=pcbnew.LoadBoard(sys.argv[1])
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
code=b.FindNet('GND').GetNetCode()
F=b.GetLayerID('F.Cu')
# obstacles: non-GND tracks/vias (all layers, via goes through all), non-GND pads on any copper layer
segs=[];circ=[]
for t in b.GetTracks():
    if t.GetNetCode()==code: continue
    s=(t.GetStart().x/1e6,t.GetStart().y/1e6);e=(t.GetEnd().x/1e6,t.GetEnd().y/1e6)
    if t.Type()==pcbnew.PCB_VIA_T: circ.append((s,t.GetWidth(F)/2e6,0.075))
    else: segs.append((s,e,t.GetWidth()/2e6))
pads=[]
for f in b.GetFootprints():
    for p in f.Pads():
        if p.GetNetCode()==code or not p.IsOnCopperLayer(): continue
        pads.append(p)
def sd(p,a,c):
    ax,ay=a;cx,cy=c;px,py=p;dx,dy=cx-ax,cy-ay;l=dx*dx+dy*dy
    t=0 if l==0 else max(0,min(1,((px-ax)*dx+(py-ay)*dy)/l));return math.hypot(px-ax-t*dx,py-ay-t*dy)
_pc={}
def padpoly(p):
    k=id(p)
    if k not in _pc:
        L=F if p.IsOnLayer(F) else p.GetLayerSet().CuStack()[0]
        sh=p.GetEffectivePolygon(L).Outline(0)
        _pc[k]=([(sh.CPoint(i).x/1e6,sh.CPoint(i).y/1e6) for i in range(sh.PointCount())],sh)
    return _pc[k]
def polyd(pp,pt):
    pts,sh=pp
    if sh.PointInside(pcbnew.VECTOR2I(int(pt[0]*1e6),int(pt[1]*1e6))): return 0
    return min(sd(pt,pts[i],pts[(i+1)%len(pts)]) for i in range(len(pts)))
def margin(x,y):
    m=9
    for a,c,w in segs: m=min(m,sd((x,y),a,c)-w-0.275)   # hole clearance 0.2 + drill r 0.075
    for c,r,_ in circ: m=min(m,math.hypot(x-c[0],y-c[1])-r-0.15-0.1, math.hypot(x-c[0],y-c[1])-0.075-0.075-0.2)
    v=pcbnew.VECTOR2I(int(x*1e6),int(y*1e6))
    for p in pads:
        d=polyd(PADP[p.m_Uuid.AsString()] if False else padpoly(p),(x,y))
        m=min(m,d-0.15-0.1)
    return m
for z in b.Zones():
    if z.GetNetCode()!=code or not z.IsOnLayer(F): continue
    poly=z.GetFilledPolysList(F)
    for i in range(poly.OutlineCount()):
        o=poly.Outline(i); a=o.Area()/1e12
        if a<0.1 or a>100: continue
        if any(t.GetNetCode()==code and o.PointInside(t.GetStart()) for t in b.GetTracks()): continue
        bb=o.BBox(); best=None
        for ix in range(60):
            for iy in range(60):
                x=bb.GetX()/1e6+bb.GetWidth()/1e6*(ix+.5)/60; y=bb.GetY()/1e6+bb.GetHeight()/1e6*(iy+.5)/60
                v=pcbnew.VECTOR2I(int(x*1e6),int(y*1e6))
                if not o.PointInside(v): continue
                op=[(o.CPoint(k).x/1e6,o.CPoint(k).y/1e6) for k in range(o.PointCount())]; din=min(sd((x,y),op[k],op[(k+1)%len(op)]) for k in range(len(op)))
                m=min(margin(x,y),din-0.13)
                if best is None or m>best[0]: best=(m,x,y)
        print(f"island area={a:.2f} bbox=({bb.GetX()/1e6:.2f},{bb.GetY()/1e6:.2f}) best={best}")
