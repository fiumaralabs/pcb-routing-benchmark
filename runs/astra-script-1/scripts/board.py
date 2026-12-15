import os,math,sys,time,json,subprocess
import pcbnew as k
from placement import loc,groups
mm=lambda x:round(x*1e6)
def point(x,y):return k.VECTOR2I(mm(x+100),mm(y+80))
def tup(xy):return round(xy.x/1e6-100,6),round(xy.y/1e6-80,6)
def size(x,y):return k.VECTOR2I(mm(x),mm(y))
def angle(x):return k.EDA_ANGLE(x,k.DEGREES_T)
boardpath='out/c1.kicad_pcb'
b=k.LoadBoard('hardware/c1/c1.kicad_pcb')
F={a.GetReference():a for a in b.GetFootprints()}
nets={n.GetNetname().split('/')[-1]:n for n in b.GetNetsByNetcode().values()}
layers=[k.F_Cu,k.In1_Cu,k.In2_Cu,k.In3_Cu,k.In4_Cu,k.B_Cu]
def showref(ref,x,y,ang=0,h=.55,w=.5,layer=k.F_SilkS):
 txt=F[ref].Reference()
 txt.SetVisible(True); txt.SetLayer(layer);txt.SetTextSize(size(w,h))
 txt.SetTextThickness(mm(max(.085,.15*h)))
 txt.SetTextAngle(angle(ang));txt.SetPosition(point(x,y))
def drawoutline():
 ob=k.PCB_SHAPE(b)
 ob.SetShape(k.SHAPE_T_RECT); ob.SetLayer(k.Edge_Cuts)
 ob.SetStart(point(0,0));ob.SetEnd(point(33,31)); ob.SetWidth(mm(.05));b.Add(ob)
def place(item):
 ref,x,y,a=item
 f=F[ref]
 f.SetOrientationDegrees(a); f.SetPosition(point(x,y))
 f.Reference().SetVisible(False)
 f.Value().SetVisible(False)
 if ref!='J20':
  big=ref in ['U3','U5','U8','U10','J1','J2','J10','L1']
  showref(ref,x,y,0 if big else a, .65 if big else .4,.55 if big else .29,k.F_Fab)
def padinfo():
 data={}
 for ref,f in F.items():
  if ref not in loc:continue
  x,y,a=loc[ref]
  pts=[t for s in f.GraphicalItems() if s.GetLayer()==k.F_CrtYd and hasattr(s,'GetStart') for t in (s.GetStart(),s.GetEnd())]
  padlist=[]
  for pad in f.Pads():
   if not pad.GetNumber():continue
   n=pad.GetNetname().split('/')[-1]
   w,h=pad.GetSize().x/1e6,pad.GetSize().y/1e6
   if pad.GetOrientationDegrees()%180:w,h=h,w
   shape=pad.GetShape()
   rad=min(w,h)/2 if shape in (0,2) else (pad.GetRoundRectCornerRadius()/1e6 if shape==4 else 0)
   lay='A' if pad.GetDrillSize().x else ('F' if pad.IsOnLayer(k.F_Cu) else 'B')
   padlist.append([ref+'.'+pad.GetNumber(),n,*tup(pad.GetPosition()),w,h,rad,lay,shape])
  box=[min(tup(t)[0] for t in pts),min(tup(t)[1] for t in pts),max(tup(t)[0] for t in pts),max(tup(t)[1] for t in pts)] if pts else []
  data[ref]=dict(pos=[x,y,a],court=box,pads=padlist)
 json.dump(data,open('scripts/data/layout.json','w'),indent=1)
 for ref,d in sorted(data.items()):
  if ref=='J20':continue
  x,y,X,Y=d['court']
  if min(x,y,33-X,31-Y)<1.50: print('Margin',ref,x,y,X,Y)
  for ref2,d2 in sorted(data.items()):
   if ref2<=ref or ref2=='J20':continue
   u,v,U,V=d2['court']
   dx,dy=min(X,U)-max(x,u),min(Y,V)-max(y,v)
   if min(dx,dy)>-.015:print(ref,ref2,round(dx,4),round(dy,4),d['court'],d2['court'])
def save(dest=boardpath):
 assert k.SaveBoard(dest,b)
if __name__=='__main__':
 drawoutline()
 print('Missing',set(F)-set(loc),len(loc))
 for label,g in groups:
  for item in g:place(item)
 padinfo()
 save()
