import json,math
from call import call
from frame import frame
parts=json.load(open('tooling/parts.json'));plan=json.load(open('tooling/placement.json'))
def pad(r,n):
 p=next(p for p in parts[r]['pads'] if p['n']==str(n));x,y,a=plan[r];c=round(math.cos(math.radians(a)));s=round(math.sin(math.radians(a)))
 return [round(x+c*p['x']+s*p['y'],6),round(y-s*p['x']+c*p['y'],6)],p['net']
def route(net,points,w=.199):
 for a,b in zip(points,points[1:]):
  if a==b:continue
  result=call('route_trace',{'start':dict(zip(['x','y'],a)),'end':dict(zip(['x','y'],b)),'layer':'F.Cu','width':w,'net':net})
  assert result.get('success'),result
 call('save_project');print(frame('route',net),flush=True)
def connect(r,n,s,m):
 a,net=pad(r,n);b,net2=pad(s,m);assert net==net2;route(net,[a,b])
connect('J1',1,'U3',35)
connect('U10','B9','J10',1)
connect('U5',31,'L4',1)
connect('L4',2,'L5',1)
connect('L5',2,'L6',1)
connect('L6',2,'J2',1)
a,net=pad('C40',1);route(net,[[25.3,14.9],[25.98,14.9],a])
a,net=pad('C41',1);route(net,[[25.3,12.55],a])
a,net=pad('C42',1);route(net,[[25.3,11.88],[26.15,11.88],a])
