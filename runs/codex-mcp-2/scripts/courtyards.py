import pcbnew as p,json
b=p.LoadBoard('out/c1.kicad_pcb');out={}
for f in b.GetFootprints():
 pos=f.GetPosition();bb=None
 for g in f.GraphicalItems():
  if g.GetLayer()==p.F_CrtYd:
   if bb is None:bb=g.GetBoundingBox()
   else:bb.Merge(g.GetBoundingBox())
 if bb is None:bb=f.GetBoundingBox(False,False)
 out[f.GetReference()]=[round(p.ToMM(v),5) for v in [bb.GetX()-pos.x,bb.GetY()-pos.y,bb.GetRight()-pos.x,bb.GetBottom()-pos.y]]
print(json.dumps(out,indent=2))
