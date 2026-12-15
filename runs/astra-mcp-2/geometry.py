import pcbnew as k,math,json,sys,re
b=k.LoadBoard(sys.argv[1] if len(sys.argv)>1 else 'out/c1.kicad_pcb')
def point(p):return [round(p.x*1e-6,5),round(p.y*1e-6,5)]
def box(obj):
 r=obj.GetBoundingBox()
 return [*point(r.GetPosition()),*point(r.GetEnd())]
data={}
for f in b.GetFootprints():
 name=f.GetReference()
 x,y=point(f.GetPosition()); a=f.GetOrientationDegrees(); co=round(math.cos(math.radians(a)),8);si=round(math.sin(math.radians(a)),8)
 def loc(x1,y1):return [round((x1-x)*co-(y1-y)*si,5),round((x1-x)*si+(y1-y)*co,5)]
 def lb(boxes):
  if not boxes:return []
  pts=[loc(xx,yy) for x1,y1,x2,y2 in boxes for xx,yy in ((x1,y1),(x2,y2))]
  return [min(x for x,y in pts),min(y for x,y in pts),max(x for x,y in pts),max(y for x,y in pts)]
 pads=[]
 for p in f.Pads():
  px,py=point(p.GetPosition())
  w,h=point(p.GetSize()); ang=(p.GetOrientationDegrees()-a)%180
  if abs(ang-90)<0.0001:w,h=h,w
  pads.append([p.GetNumber(),p.GetNetname(),*loc(px,py),w,h,point(p.GetDrillSize())[0],p.GetLayerName(),str(p.GetShape())])
 gr=list(f.GraphicalItems())
 d=dict(footprint=f.GetFPIDAsString(),at=[x,y,a],side=f.GetLayerName(),pads=pads,cr=lb([box(t) for t in gr if t.GetLayer()==k.F_CrtYd]),fab=lb([box(t) for t in gr if t.GetLayer()==k.F_Fab]),pb=lb([box(p) for p in f.Pads()]),silk=[lb([box(t)]) for t in gr if t.GetLayer()==k.F_SilkS],ref=[f.Reference().IsVisible(),*loc(*point(f.Reference().GetPosition())),f.Reference().GetTextAngle().AsDegrees()])
 data[name]=d
json.dump(data,open('logs/'+('input' if len(sys.argv)>1 else 'current')+'.json','w'))
seen=set()
for name in sorted(data,key=lambda x:(re.sub('[0-9]','',x),int(re.sub('[A-Z]','',x)))):
 d=data[name]; fp=d['footprint']
 if fp not in seen:
  seen.add(fp)
  print('\n',fp, 'cr',d['cr'],'fab',d['fab'],'pads',d['pb'],'silk',len(d['silk']))
  for n,net,xx,yy,w,h,dr,l,sh in d['pads']:
   if name=='J20' and n not in ['1','2','14','15','28','29','42','43','56','5','8','11']:continue
   print(n,net,xx,yy,w,h,dr,l,sh)
 print(name, d['at'],d['ref'], ' '.join(x[1].split('/')[-1] for x in d['pads']) if len(d['pads'])<10 else '')
print(len(data),len(list(b.GetTracks())),len(b.Zones()),b.GetConnectivity().GetUnconnectedCount(False))
