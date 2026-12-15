import pcbnew,json
b=pcbnew.LoadBoard('hardware/c1/c1.kicad_pcb')
a={}
for f in b.GetFootprints():
 f.SetPosition(pcbnew.VECTOR2I(0,0)); box=f.GetBoundingBox(False,False)
 a[f.GetReference()]={'value':f.GetValue(),'bbox':[pcbnew.ToMM(x) for x in (box.GetLeft(),box.GetTop(),box.GetRight(),box.GetBottom())], 'pads':[{ 'n':p.GetNumber(),'net':p.GetNetname(),'xy':[pcbnew.ToMM(p.GetPosition().x),pcbnew.ToMM(p.GetPosition().y)],'size':[pcbnew.ToMM(p.GetSize().x),pcbnew.ToMM(p.GetSize().y)]} for p in f.Pads()]}
json.dump(a,open('parts.json','w'),indent=2)
for r,d in a.items():
 print(r,d['value'],d['bbox'])
 if r.startswith(('U','J','Y','L')): print(d['pads'])
print('DSN', [x for x in dir(pcbnew) if 'SPECCTRA' in x])
