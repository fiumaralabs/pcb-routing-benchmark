import pcbnew,json,math
from pathlib import Path
b=pcbnew.LoadBoard('out/c1.kicad_pcb');nets={n['pattern']for n in json.load(open('hardware/c1/c1.kicad_pro'))['net_settings']['netclass_patterns']if n['netclass']=='RF50'};polys=[z.GetFilledPolysList(pcbnew.F_Cu)for z in b.Zones()if z.IsOnLayer(pcbnew.F_Cu)and z.GetNetname()=='GND'];out={}
for net in sorted(nets):
 samples=0;left=0;right=0;both=0
 for t in b.GetTracks():
  if isinstance(t,pcbnew.PCB_VIA)or t.GetNetname()!=net:continue
  a=t.GetStart();e=t.GetEnd();ax=pcbnew.ToMM(a.x);ay=pcbnew.ToMM(a.y);dx=pcbnew.ToMM(e.x-a.x);dy=pcbnew.ToMM(e.y-a.y);d=math.hypot(dx,dy)
  if d<.3:continue
  off=pcbnew.ToMM(t.GetWidth())/2+.16+.05;n=max(1,math.ceil((d-.3)/.05))
  for i in range(n+1):
   f=(.15+(d-.3)*i/n)/d;x=ax+dx*f;y=ay+dy*f
   p=pcbnew.VECTOR2I(pcbnew.FromMM(x-dy/d*off),pcbnew.FromMM(y+dx/d*off));q=pcbnew.VECTOR2I(pcbnew.FromMM(x+dy/d*off),pcbnew.FromMM(y-dx/d*off));l=any(poly.Contains(p)for poly in polys);r=any(poly.Contains(q)for poly in polys);samples+=1;left+=l;right+=r;both+=l and r
 out[net]={'samples':samples,'both_sides_ground_percent':round(both/samples*100,2)if samples else None,'left_ground_percent':round(left/samples*100,2)if samples else None,'right_ground_percent':round(right/samples*100,2)if samples else None}
result={'method':'Samples 0.05 mm inside the nominal top GND pour beyond the 0.16 mm RF copper-edge gap; excludes 0.15 mm at each track-segment end. Geometric screening only, not impedance verification.','nets':out}
Path('rf-coplanar-check.json').write_text(json.dumps(result,indent=2));print(json.dumps(result))
