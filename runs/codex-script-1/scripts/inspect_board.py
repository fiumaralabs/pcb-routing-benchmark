import pcbnew as p,json
b=p.LoadBoard('hardware/c1/c1.kicad_pcb')
def mm(v): return round(p.ToMM(v),4)
r={}
for f in sorted(b.GetFootprints(),key=lambda f:f.GetReference()):
 o=f.GetPosition();bb=f.GetBoundingBox(False,False)
 r[f.GetReference()]={'value':f.GetValue(),'fp':str(f.GetFPID().GetLibItemName()),'bounds':[mm(bb.GetLeft()-o.x),mm(bb.GetTop()-o.y),mm(bb.GetRight()-o.x),mm(bb.GetBottom()-o.y)],'pads':[{'n':x.GetNumber(),'net':x.GetNetname(),'pos':[mm(x.GetPosition().x-o.x),mm(x.GetPosition().y-o.y)],'size':[mm(x.GetSize().x),mm(x.GetSize().y)],'layers':x.GetLayerSet().FmtBin()} for x in f.Pads()]}
open('parts.json','w').write(json.dumps(r,indent=2))
for ref,x in r.items():
 print(ref,x['value'],x['bounds'])
 print(' '.join(f"{a['n']}:{a['net']}@{a['pos']}" for a in x['pads']))
print('API', [x for x in dir(p) if 'SPECCTRA' in x or 'DSN' in x])
