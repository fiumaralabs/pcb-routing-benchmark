from describe import *
from math import *
from PIL import Image,ImageDraw,ImageFont
from collections import defaultdict
items={};groups={};col={};pads={};ct={}
def pos(r,x,y,a=0):
 items[r]=(x,y,a)
 d=D[r];ox,oy=d['p']
 co=round(cos(radians(a)));si=round(sin(radians(a)))
 def pt(X,Y):return (round(x+(X-ox)*co+(Y-oy)*si,5),round(y-(X-ox)*si+(Y-oy)*co,5))
 def tr(l,t,h,b):
  x1,y1=pt(l,t);x2,y2=pt(h,b);return(min(x1,x2),min(y1,y2),max(x1,x2),max(y1,y2))
 ct[r]=tr(*(bbox(d['ct']) if d['ct'] else d['bb']))
 for p in d['pads']:
  n,net,px,py,l,t,rr,bb,sh,fr,ba,h,rd=p
  k=f'{r}.{n}'
  while k in pads:k+='_'
  pads[k]=(net,*pt(px,py),*tr(l,t,rr,bb),sh,fr,ba,h,rd)
def group(name,color,*arr):
 groups[name]=[a[0] for a in arr]
 for a in arr:col[a[0]]=color;pos(*a)
pos("J20",16.5,15.5)
def check():
 print('placed',len(items),'todo',sorted(set(D)-set(items)))
 for r in list(items)[1:]:
  l,t,h,b=ct[r]
  if l<0.24 or h>32.76 or t<.24 or b>30.76: print("Edge",r,ct[r])
  for k,(_,_,_,L,T,H,B,_,front,*_) in pads.items():
   if k.startswith('J20.') and front and hypot(max(0,l-H,L-h),max(0,t-B,T-b))<.4999:print("cast",r,k,ct[r])
  for v in list(items)[1:]:
   if v==r:break
   L,T,H,B=ct[v]
   if L<h and l<H and t<B and T<b:print('overlap',r,v,round(min(h,H)-max(l,L),3),round(min(b,B)-max(t,T),3))
def draw(file='tmp/plan.png',scale=45,show=True):
 s=scale;im=Image.new('RGB',(34*s,32*s),'#101824'); g=ImageDraw.Draw(im,'RGBA')
 tr=lambda *a:tuple((v+.5)*s for v in a)
 fonts={}
 def string(x,y,txt,size,color):
  if size not in fonts:fonts[size]=ImageFont.truetype('/System/Library/Fonts/Monaco.ttf',int(size*s))
  g.text(tr(x,y),txt,color,anchor='mm',font=fonts[size],stroke_width=1,stroke_fill='#0A0D11')
 g.rectangle(tr(0,0,33,31),fill='#1b2832',outline='#fff4f4')
 for i in range(1,33):
  g.line(tr(i,0,i,31),'#36485a');string(i,-.23,str(i),.25,'white');string(i,31.2,str(i),.25,'white')
 for i in range(1,31):
  g.line(tr(0,i,33,i),'#36485a');string(-.23,i,str(i),.25,'white')
 for r,(l,t,h,b) in list(ct.items())[1:]:
  g.rectangle(tr(l,t,h,b),outline=col[r],fill=col[r]+'39')
 for k,(n,x,y,l,t,h,b,sh,fr,ba,dr,rd) in pads.items():
  fill='#639f98' if n=='GND' else '#d24a48' if n in ['VIN','VDD_HOST_1V8'] else '#8d7e74' if short(n)=='NC' else '#daa268'
  if not fr: g.rectangle(tr(l,t,h,b),outline='#8693a4');continue
  g.rounded_rectangle(tr(l,t,h,b),radius=(min(h-l,b-t)/2 if sh in [0,2] else rd)*s,fill=fill)
  if dr:g.ellipse(tr(x-dr/2,y-dr/2,x+dr/2,y+dr/2),fill='#101824')
  if show and k.startswith(('U','J20','Q')):string(x,y,k.split('.')[1],.2,'#fdfadd')
 for r,(x,y,a) in list(items.items())[1:]:
  string(x,y,r,.28 if len(D[r]['pads'])==2 else .46,'#fffdd1')
 im.save(file)
if __name__=='__main__':
 exec(open('layout.py').read());check();draw()
 json.dump([items,groups,pads],open("plan.json","w"))
