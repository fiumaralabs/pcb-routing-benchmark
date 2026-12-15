import pcbnew as p, json, sys
b=p.LoadBoard(sys.argv[1])
u=lambda v:round(p.ToMM(v),5)
def box(r):return [u(r.GetX()),u(r.GetY()),u(r.GetRight()),u(r.GetBottom())]
data=[]
for f in b.GetFootprints():
 pos=f.GetPosition(); pads=[]
 for z in f.Pads():
  q=z.GetPosition();s=z.GetSize()
  pads.append(dict(n=z.GetNumber(),net=z.GetNetname(),x=u(q.x),y=u(q.y),dx=u(q.x-pos.x),dy=u(q.y-pos.y),size=[u(s.x),u(s.y)],layers=[b.GetLayerName(k) for k in z.GetLayerSet().Seq()]))
 data.append(dict(ref=f.GetReference(),val=f.GetValue(),x=u(pos.x),y=u(pos.y),rot=f.GetOrientationDegrees(),bbox=box(f.GetBoundingBox(False,False)),courtyard=box(f.GetBoundingBox(False,False)),pads=pads))
print(json.dumps(data,indent=2))
