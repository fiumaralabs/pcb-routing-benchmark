import pcbnew as p,json
b=p.LoadBoard('out/c1.kicad_pcb');b.BuildConnectivity();c=b.GetConnectivity()
print([n for n in dir(c) if any(s in n.lower() for s in ['rat','edge','connect','item'])])
z=next(z for z in b.Zones() if z.GetLayer()==p.F_Cu);pol=z.GetFilledPolysList(p.F_Cu)
print('ZONE',[(n) for n in dir(z) if any(s in n.lower() for s in ['island','fill'])]);print('POLY',pol.OutlineCount(),[(n) for n in dir(pol) if any(s in n.lower() for s in ['outline','polygon','contour'])])
for i in range(pol.OutlineCount()):
 a=pol.Outline(i);bb=a.BBox();print(i, [p.ToMM(v) for v in [bb.GetX(),bb.GetY(),bb.GetRight(),bb.GetBottom()]])
