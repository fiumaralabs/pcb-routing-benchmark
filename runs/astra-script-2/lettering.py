from build import *
b=k.LoadBoard(str(out))
vias=[(local(t.GetPosition()), t.GetNetname().split('/')[-1]) for t in b.GetTracks() if isinstance(t,k.PCB_VIA)]
for t in b.Drawings():
    if not isinstance(t,k.PCB_TEXT) or t.GetLayer()!=k.F_SilkS:continue
    q=t.GetBoundingBox()
    left,top=local(q.GetOrigin())
    bottom=round(top+q.GetHeight()/1.e6,3)
    right=round(left+q.GetWidth()/1.e6,3)
    near=[(x,y) for (x,y),n in vias if (left-.14<x<right+.14 and top-.14<y<bottom+.14)]
    if near:print(t.GetText(),left,top,right,bottom,near)
