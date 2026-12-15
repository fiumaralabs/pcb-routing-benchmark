from common import *
import math,sys
b=p.LoadBoard(sys.argv[1] if len(sys.argv)>1 else 'out/c1.kicad_pcb')
def box(item):
 r=item.GetBoundingBox(False,False) if isinstance(item,p.FOOTPRINT) else item.GetBoundingBox()
 return [p.ToMM(x) for x in [r.GetLeft(),r.GetTop(),r.GetRight(),r.GetBottom()]]
j=next(f for f in b.GetFootprints() if f.GetReference()=='J20')
pads=[x for x in j.Pads() if x.GetAttribute()==p.PAD_ATTRIB_PTH]
for f in b.GetFootprints():
 if f==j:continue
 r=box(f);ds=[]
 for x in pads:
  q=box(x);ds.append((math.hypot(max(q[0]-r[2],r[0]-q[2],0),max(q[1]-r[3],r[1]-q[3],0)),x.GetNumber()))
 d,n=min(ds)
 if d<.5:print(f.GetReference(),round(d,4),n,r)
