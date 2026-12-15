import json,sys,math,itertools
raw=json.load(open('logs/input.json'))
P={}; groups=[]; rects={}; pads={}; nets={}; boxes={}
def transform(x,y,deg):
 return [(x,y),(y,-x),(-x,-y),(-y,x)][int(deg//90)%4]
def group(title,*parts):
 gr={}
 for ref,x,y,*angle in parts:
  assert ref not in P,ref
  deg=angle[0] if angle else 0
  P[ref]=(x,y,deg)
  gr[ref]=dict(x=round(x+100,6),y=round(y+90,6),rotation=deg,unit='mm',layer='F.Cu')
  f=raw[ref]
  for typ in ['cr','fab','pb']:
   if not f[typ]:continue
   x0,y0,x1,y1=f[typ]
   a,b=transform(x0,y0,deg);c,d=transform(x1,y1,deg)
   box=(round(x+min(a,c),4),round(y+min(b,d),4),round(x+max(a,c),4),round(y+max(b,d),4))
   if typ=='cr':rects[ref]=box
   boxes[ref,typ]=box
  for n,net,px,py,w,h,dr,l,sh in f['pads']:
   if not n:continue
   dx,dy=transform(px,py,deg)
   if deg%180:w,h=h,w
   key=ref+'.'+n
   if key in pads:key+='b'
   netid=net.split('/')[-1]
   if netid in nets:assert nets[netid]==net
   nets[netid]=net
   pads[key]=(round(x+dx,5),round(y+dy,5),w,h,netid,dr,sh)
 groups.append([title,gr])
group('Carrier',('J20',16.5,15.5))
