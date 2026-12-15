import pcbnew as p, json, os
b=p.LoadBoard(os.path.abspath('hardware/c1/c1.kicad_pcb'))
data={}
def mm(a):return round(a/1.e6,6)
def point(q):return [mm(q.x),mm(q.y)]
def box(r):return [mm(r.GetLeft()),mm(r.GetTop()),mm(r.GetRight()),mm(r.GetBottom())]
for fp in sorted(b.GetFootprints(),key=lambda f:(f.GetReference()[:1],len(f.GetReference()),f.GetReference())):
 r=fp.GetReference()
 fp.SetPosition(p.VECTOR2I(0,0))
 pads=[]
 for a in fp.Pads():
  pads.append([a.GetNumber(),a.GetNetname(), *point(a.GetPosition()), *point(a.GetSize()), a.GetOrientationDegrees(), point(a.GetDrillSize())[0], a.GetLayer(),a.GetShape(), *point(a.GetOffset())])
 data[r]={'bbox':box(fp.GetBoundingBox(False)),'pads':pads,'value':fp.GetValue(),'silk':fp.Reference().IsVisible(),'cy':[box(item.GetBoundingBox()) for item in fp.GraphicalItems() if item.GetLayer()==p.F_CrtYd]}
 print(r, data[r]['bbox'], 'S' if data[r]['silk'] else '-', 'CY' if data[r]['cy'] else '', end=' ')
 for i,(num,n,x,y,w,h,ang,hole,layer,shape,ox,oy) in enumerate(pads):
  if r.startswith(('J','U','Q','Y')):print('\n',num,x,y,w,h,ang if ang else '',hole if hole else '',layer if layer else '',shape,(ox,oy) if ox or oy else '',n.split('/')[-1],end='')
  else:print((x,y,w,h),n.split('/')[-1],end=' ')
 print()
print('board',len(data),len(b.GetNetsByNetcode()))
json.dump(data,open('work/parts.json','w'),indent=1)
