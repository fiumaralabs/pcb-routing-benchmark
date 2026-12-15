from math import hypot
def pd(x,y,xa,ya,xb,yb):
 dx=xb-xa;dy=yb-ya
 t=max(0,min(1,((x-xa)*dx+(y-ya)*dy)/(dx*dx+dy*dy or 1)))
 return hypot(x-xa-t*dx,y-ya-t*dy)
def sd(x,y,x1,y1,x2,y2,x3,y3):
 u=(x1-x)*(y2-y)-(y1-y)*(x2-x);v=(x1-x)*(y3-y)-(y1-y)*(x3-x)
 s=(x3-x2)*(y-y2)-(y3-y2)*(x-x2);t=(x3-x2)*(y1-y2)-(y3-y2)*(x1-x2)
 if u*v<0 and s*t<0:return 0
 return min(pd(x,y,x2,y2,x3,y3),pd(x1,y1,x2,y2,x3,y3),pd(x2,y2,x,y,x1,y1),pd(x3,y3,x,y,x1,y1))
def boxdist(xa,ya,xb,yb,x,y,w,h,r):
 x1=x-w/2+r;x2=x+w/2-r;y1=y-h/2+r;y2=y+h/2-r
 if x1<=xa<=x2 and y1<=ya<=y2:return -r
 return min(sd(xa,ya,xb,yb,*a) for a in ((x1,y1,x1,y2),(x1,y2,x2,y2),(x2,y2,x2,y1),(x2,y1,x1,y1)))-r
def validate(pads,route,rf):
 bad=[];vip=[];mind=100
 for i,t in enumerate(route):
  n,w,l,xa,ya,*end=t;v=l=='v'
  xb,yb=end or (xa,ya)
  lo=min(xa,xb)-w/2-.28;hi=max(xa,xb)+w/2+.28;bot=min(ya,yb)-w/2-.28;top=max(ya,yb)+w/2+.28
  if min(lo,bot,33-hi,31-top)<-.03001:bad.append(('edge',t))
  for k,(x,y,p,q,m,d,sh) in pads.items():
   if k.startswith('L1.'):p,q=3.7,1.05;y+=(.225 if k=='L1.1' else -.225)
   if x+p/2<lo or x-p/2>hi or y+q/2<bot or y-q/2>top:continue
   if not v and not d and l!=('B.Cu' if k.startswith('J20.') else 'F.Cu'):continue
   if n==m and not v:continue
   r=min(p,q)*(.5 if str(sh) in ['0','2'] else 0 if str(sh)!='4' else .18)
   ds=boxdist(xa,ya,xb,yb,x,y,p,q,r)
   if n==m:
    if ds<.15-1e-6:vip.append((n,k,round(ds,3),xa,ya))
    continue
   gap=ds-w/2;need=max(.15 if n in rf or m in rf else .10,.125 if v else .10)
   if gap+1e-6<need:bad.append((k,round(gap,4),t))
  for t2 in route[:i]:
   m,ww,ll,x,y,*other=t2
   vv=ll=='v'
   if not (v or vv or l==ll) or (n==m and not(v and vv)):continue
   xx,yy=other or (x,y)
   if max(x,xx)+ww/2<lo or min(x,xx)-ww/2>hi or max(y,yy)+ww/2<bot or min(y,yy)-ww/2>top:continue
   ds=sd(xa,ya,xb,yb,x,y,xx,yy)
   gap=ds-(w+ww)/2;need=.05 if n==m else max(.15 if n in rf or m in rf else .10,.125 if v or vv else .10)
   if gap+1e-6<need:bad.append((t2,round(gap,4),t))
 print('conflicts',len(bad))
 for row in bad[:60]:print(*row)
 if vip:print('via over same pad',len(vip),vip[:24])
