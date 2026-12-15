import pcbnew as p
b=p.LoadBoard('out/c1.kicad_pcb');b.BuildConnectivity();c=b.GetConnectivity();n=b.FindNet('GND').GetNetCode();r=c.GetRatsnestForNet(n)
print(type(r),[v for v in dir(r) if not v.startswith('_')])
for m in ['GetUnconnected','GetEdges','Edges']:
 if hasattr(r,m):
  e=getattr(r,m)();print(m,type(e),len(e))
  for v in e:
   print(type(v),[i for i in dir(v) if not i.startswith('_')])
   for name in ['GetSourceNode','GetTargetNode','GetSource','GetTarget']:
    if hasattr(v,name):
     q=getattr(v,name)();print(name,type(q),[i for i in dir(q) if not i.startswith('_')])
     for nn in ['Pos','GetPosition','GetPos']:
      if hasattr(q,nn):a=getattr(q,nn)();print('POS',p.ToMM(a.x),p.ToMM(a.y))
