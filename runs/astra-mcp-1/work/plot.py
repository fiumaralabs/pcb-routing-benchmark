from routing import *
from PIL import Image,ImageDraw,ImageFont
def plot(x0=0,y0=0,x1=33,y1=31,s=60,l=0,fn='tmp/r.png',include=False):
 im=Image.new('RGB',(int((x1-x0)*s),int((y1-y0)*s)),'#18212e');g=ImageDraw.Draw(im,'RGBA')
 tr=lambda *a:tuple((v-[x0,y0][i%2])*s for i,v in enumerate(a))
 fonts={}
 def string(x,y,txt,size,color):
  size=int(size*s)
  if size not in fonts:fonts[size]=ImageFont.truetype('/System/Library/Fonts/Monaco.ttf',size)
  g.text(tr(x,y),txt,color,anchor='mm',font=fonts[size],stroke_width=1,stroke_fill='#0A0D11')
 def circle(x,y,r,fill):
  g.ellipse(tr(x-r,y-r,x+r,y+r),fill)
 for i in range(0,331,5):
  c='#344451' if i%10==0 else '#25303f'
  g.line(tr(i/10,y0,i/10,y1),c);g.line(tr(x0,i/10,x1,i/10),c)
  if i%10==0:
   string(i/10,y0+.11,str(i//10),.19,'white');string(x0+.165,i/10,str(i//10),.19,'white')
 palette=['#8dceea','#96bd70','#ded374','#fa8865','#ffc8db','#e8b052','#b7a5ed','#a49696','#f98f95','#b8e3ac']
 def col(n):
  if n=='GND':return '#469c93'
  if short(n)=='NC':return '#857d79'
  if n=='VIN' or n=='VDD_HOST_1V8':return '#d34252'
  return palette[sum(ord(c)*i for i,c in enumerate(n))%len(palette)]
 names=[]
 for k,(n,x,y,a,t,h,b,sh,fr,ba,dr,rd) in P.items():
  if h<x0 or a>x1 or t>y1 or b<y0:continue
  if not (dr or fr and l==0 or ba and l==5):continue
  g.rounded_rectangle(tr(a,t,h,b),radius=(min(h-a,b-t)/2 if sh in [0,2] else rd)*s,fill=col(n)+'c5')
  if dr:circle(x,y,dr/2,'#12151a')
  if k.startswith(('U','J','Q')):names.append((x,y,k.split('.')[1],.165))
  elif k[-1]=='1':
   r=k.split('.')[0];names.append((*I[r][:2],r,.21))
 for a in actions.values():
  for n,L,x,y,X,Y,w,h in a:
   if L!=layers[l] or h:continue
   g.line(tr(x,y,X,Y),col(n),width=int(w*s));circle(x,y,w/2,col(n));circle(X,Y,w/2,col(n))
 for a in actions.values():
  for n,L,x,y,X,Y,w,h in a:
   if h:
    circle(x,y,w/2,col(n));circle(x,y,h/2,'#000000')
    if include and x0<x<x1 and y0<y<y1 and n!='GND':names.append((x,y,short(n).split('_')[-1][:6],.11))
 for x,y,k,z in names:string(x,y,k,z,'#ffffff')
 im.save(fn)
if __name__=='__main__':
 actions.update(json.load(open('tmp/actions.json')))
 plot(*map(float,sys.argv[1:5]),int(sys.argv[5]),int(sys.argv[6]),include=len(sys.argv)>7)
