import pcbnew as p,math,json
b=p.LoadBoard('out/c1.kicad_pcb');layer=b.GetLayerID('In1.Cu');zones=[z.GetFilledPolysList(layer) for z in b.Zones() if z.GetLayer()==layer and z.GetNetname()=='GND'];nets=list(json.load(open('logs/metrics-final.json'))['rf']);out={}
for n in nets:
 count=0;bad=[]
 for t in b.GetTracks():
  if isinstance(t,p.PCB_VIA) or t.GetNetname()!=n:continue
  a=t.GetStart();e=t.GetEnd();dx,dy=e.x-a.x,e.y-a.y;length=math.hypot(dx,dy);samples=max(2,int(p.ToMM(length)/.05)+1)
  for i in range(samples):
   for off in [-t.GetWidth()/2,0,t.GetWidth()/2]:
    q=p.VECTOR2I(round(a.x+dx*i/(samples-1)-dy/length*off),round(a.y+dy*i/(samples-1)+dx/length*off));count+=1
    if not any(z.Contains(q) for z in zones):bad.append([round(p.ToMM(q.x),5),round(p.ToMM(q.y),5)])
 out[n]={'samples':count,'missing_reference_samples':len(bad),'missing_points_mm':bad}
print(json.dumps({'method':'Centerline and both trace edges at <=0.05 mm pitch against filled In1 GND polygons','nets':out},indent=2))
