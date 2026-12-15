from inner import *
for n,l,w,p in r.traces:
 if l=='v':
  print('f',n,-1,*p[0],*p[0],w/2+.19 if w==.3 else w/2+.17)
 elif l in [2,3,4]:
  for s,t in zip(p,p[1:]):print('f',n,l,*s,*t,w/2+.17)
for _,n,x,y,w,h,rad,side,_ in r.D['J20']['pads']:
 if side=='A':
  dx=max(w-h,0)/2;dy=max(h-w,0)/2
  print('f',n,-1,x-dx,y-dy,x+dx,y+dy,.67)
def weight(n):
 if n.startswith('CARRIER_SPI'):return [999,1.15,1]
 if n.startswith('FLASH'):return [999,1.08,1.]
 if n.startswith('CARRIER_I2C'):return [999,1,1.09]
 if n.startswith('GNSS'):return [999,1.,1.02]
 if 'AIN' in n:return [999,1.07,1.]
 return [999,1.,1.015]
for name,(s,t) in targets.items():
 print('s',name,*s,*t,*weight(name))
