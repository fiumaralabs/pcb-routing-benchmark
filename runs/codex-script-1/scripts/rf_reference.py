from common import *
import math
b=p.LoadBoard(str(ROOT/'out/c1.kicad_pcb'))
zones=[z for z in b.Zones() if z.GetNetname()=='GND' and z.IsOnLayer(p.In1_Cu)]
results={}
for t in b.GetTracks():
 if 'RF50' not in t.GetNetClassName():continue
 a=xy(t.GetStart());c=xy(t.GetEnd());n=max(2,math.ceil(math.dist(a,c)/.025))
 row=results.setdefault(t.GetNetname(),{'samples':0,'missing_reference':[]})
 for i in range(n+1):
  q=tuple(a[j]+(c[j]-a[j])*i/n for j in [0,1]);row['samples']+=1
  if not any(z.HitTestFilledArea(p.In1_Cu,v(*q)) for z in zones):row['missing_reference'].append(tuple(round(x,4) for x in q))
open(ROOT/'rf-reference.json','w').write(json.dumps(results,indent=2))
print({k:{'samples':v['samples'],'missing':len(v['missing_reference'])} for k,v in results.items()})
