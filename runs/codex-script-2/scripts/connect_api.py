import pcbnew as p
b=p.LoadBoard('out/c1.kicad_pcb');c=b.GetConnectivity();print([x for x in dir(c) if any(s in x for s in ['Unconnect','Net','Rats','Connect','Item'])]);print([x for x in dir(p) if any(s in x for s in ['CN_EDGE','CN_ANCHOR','RN_NET'])]);print('ZONES',[x for x in dir(p.ZONE) if 'Fill' in x]);print('POLY',[x for x in dir(p.SHAPE_POLY_SET) if 'Outline' in x or 'Vertex' in x or 'Point' in x])
for z in b.Zones():
 if z.GetLayer()==p.F_Cu:print('outlines',z.GetFilledPolysList(p.F_Cu).OutlineCount())
