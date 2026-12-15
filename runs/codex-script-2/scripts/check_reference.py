import pcbnew as p,math,json
b=p.LoadBoard('out/c1.kicad_pcb');zones=[z.GetFilledPolysList(p.In1_Cu) for z in b.Zones() if z.GetLayer()==p.In1_Cu and z.GetNetname()=='GND']
missing=[];count=0
for t in b.GetTracks():
 if isinstance(t,p.PCB_VIA) or not any(n in t.GetNetname() for n in ['LTE_ANT','GNSS_ANT','HOST_RF','RF_MATCH','BLE_UFL']):continue
 a,c=t.GetStart(),t.GetEnd();dx,dy=c.x-a.x,c.y-a.y;length=math.hypot(dx,dy);n=max(2,math.ceil(length/p.FromMM(.05)))
 for i in range(n+1):
  for off in [-t.GetWidth()/2+1000,0,t.GetWidth()/2-1000]:
   x=round(a.x+dx*i/n-dy/length*off);y=round(a.y+dy*i/n+dx/length*off);count+=1
   if not any(z.Contains(p.VECTOR2I(x,y)) for z in zones):missing.append({'net':t.GetNetname(),'x':p.ToMM(x),'y':p.ToMM(y)})
d={'samples':count,'sampling_step_mm':.05,'sample_offsets':'center and both trace edges, inset 0.001 mm','missing_ground_reference_samples':missing,'passed':not missing};json.dump(d,open('rf-reference.json','w'),indent=2);print('RF reference',count,'samples',len(missing),'missing')
