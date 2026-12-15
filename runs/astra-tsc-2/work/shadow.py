import pcbnew as k, sys, json
from pathlib import Path
b=k.LoadBoard('out/c1.kicad_pcb')
def bounds(item):
 r=item.GetBoundingBox()
 return [r.GetLeft(),r.GetTop(),r.GetRight(),r.GetBottom()]
def body(f):
 boxes=[bounds(item) for item in f.GraphicalItems() if item.GetLayer()==k.F_Fab and type(item).__name__=='PCB_SHAPE']
 if not boxes:return bounds(f)
 return [min(p[0] for p in boxes),min(p[1] for p in boxes),max(p[2] for p in boxes),max(p[3] for p in boxes)]
def intersects(a,b,dist=60000):
 return min(a[2],b[2])+dist>max(a[0],b[0]) and min(a[3],b[3])+dist>max(a[1],b[1])
bodies={f.GetReference():body(f) for f in b.GetFootprints() if f.GetReference()!='J20'}
shadowed={}
show=[]
for f in b.GetFootprints():
 t=f.Reference()
 if not t.IsVisible() or t.GetLayer()!=k.F_SilkS:continue
 name=f.GetReference()
 box=bounds(t)
 bad=[ref for ref,bb in bodies.items() if ref!=name and intersects(box,bb,0)]
 if bad:shadowed[name]=bad
 else:show.append(name)
print('obscured',shadowed)
print('visible',show)
if len(sys.argv)>2:
 d=json.loads(Path(sys.argv[1]).read_text())
 d['hide']=sorted(set(d['hide'])|set(shadowed))
 d.pop('plans',None)
 d.pop('groundMiss',None)
 Path(sys.argv[2]).write_text(json.dumps(d,indent=1))
