import pcbnew as p,json,sys
b=p.LoadBoard(sys.argv[1]);mm=p.ToMM
edge=[];fps=list(b.GetFootprints());j=next(f for f in fps if f.GetReference()=='J20')
for z in j.Pads():
 q=z.GetPosition();x,y=mm(q.x),mm(q.y)
 if x not in [0,33] and y not in [0,31]:continue
 bb=z.GetBoundingBox();edge.append((z.GetNumber(),[mm(bb.GetX())-.5,mm(bb.GetY())-.5,mm(bb.GetRight())+.5,mm(bb.GetBottom())+.5]))
fail=[]
for f in fps:
 if f==j:continue
 bb=None
 for g in f.GraphicalItems():
  if g.GetLayer()==p.F_Fab and g.GetClass()!='PCB_TEXT':
   if bb is None:bb=g.GetBoundingBox()
   else:bb.Merge(g.GetBoundingBox())
 if bb is None:bb=f.GetBoundingBox(False,False)
 a=[mm(bb.GetX()),mm(bb.GetY()),mm(bb.GetRight()),mm(bb.GetBottom())]
 for n,q in edge:
  dx=min(a[2],q[2])-max(a[0],q[0]);dy=min(a[3],q[3])-max(a[1],q[1])
  if dx>1e-6 and dy>1e-6:fail.append({'reference':f.GetReference(),'edge_pad':n,'body_bbox':a,'keepin_box':q,'overlap':[dx,dy]})
print(json.dumps({'method':'F.Fab component-body graphics against castellation pad bounds expanded 0.5 mm','violations':fail},indent=2))
