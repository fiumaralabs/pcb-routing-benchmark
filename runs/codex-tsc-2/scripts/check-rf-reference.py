import pcbnew,json,sys,math
b=pcbnew.LoadBoard(sys.argv[1]);rf={n['pattern']for n in json.load(open('hardware/c1/c1.kicad_pro'))['net_settings']['netclass_patterns']if n['netclass']=='RF50'}
polys=[z.GetFilledPolysList(pcbnew.In1_Cu)for z in b.Zones()if z.IsOnLayer(pcbnew.In1_Cu)and z.GetNetname()=='GND']
result={}
for net in sorted(rf):
 samples=0;covered=0;length=0
 for t in b.GetTracks():
  if isinstance(t,pcbnew.PCB_VIA)or t.GetNetname()!=net:continue
  a=t.GetStart();e=t.GetEnd();d=pcbnew.ToMM(t.GetLength());length+=d;n=max(1,math.ceil(d/.05))
  for i in range(n+1):
   p=pcbnew.VECTOR2I(round(a.x+(e.x-a.x)*i/n),round(a.y+(e.y-a.y)*i/n));samples+=1;covered+=any(poly.Contains(p)for poly in polys)
 result[net]={'samples':samples,'covered_samples':covered,'centerline_ground_reference_percent':round(100*covered/samples,2)if samples else None,'length_mm':round(length,4)}
print(json.dumps(result,indent=2));open(sys.argv[2],'w').write(json.dumps(result,indent=2))
