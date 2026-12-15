import pcbnew,json,sys,math
b=pcbnew.LoadBoard(sys.argv[1]);inp=json.load(open(sys.argv[2]));source=json.load(open('input-geometry.json'));obs={o['obstacleId']:o for o in inp['obstacles']};fps={f.GetReference():f for f in b.GetFootprints()};errs=[]
for f in source:
 if f['ref'] not in fps:continue
 actual=list(fps[f['ref']].Pads())
 for p in f['pads']:
  if p['id'] not in obs:continue
  o=obs[p['id']];match=[q for q in actual if q.GetNumber()==p['number'] and q.GetNetname()==p['net'] and q.IsOnLayer(pcbnew.F_Cu)==('F.Cu' in p['layers'])]
  if not match:errs.append((f['ref'],p['number'],'missing'));continue
  d=min(math.hypot(pcbnew.ToMM(q.GetPosition().x)-50-o['center']['x'],50-pcbnew.ToMM(q.GetPosition().y)-o['center']['y']) for q in match)
  if d>2e-6:errs.append((f['ref'],p['number'],d))
  q=min(match,key=lambda q:math.hypot(pcbnew.ToMM(q.GetPosition().x)-50-o['center']['x'],50-pcbnew.ToMM(q.GetPosition().y)-o['center']['y']))
  bb=q.GetBoundingBox();w=pcbnew.ToMM(bb.GetWidth());h=pcbnew.ToMM(bb.GetHeight())
  if abs(w-o['width'])>1e-5 or abs(h-o['height'])>1e-5:errs.append((f['ref'],p['number'],'dimensions',(w,h),(o['width'],o['height'])))
print('Pad centre discrepancies:',errs)
print('Footprints',len(fps),'top',sum(f.GetLayer()==pcbnew.F_Cu for f in fps.values()),'copper layers',b.GetCopperLayerCount())
