from geom import *
from call import call
from frame import frame
from collections import defaultdict
by_net=defaultdict(list)
for p in pads:
 if p['net'] and p['net']!='GND' and not p['net'].startswith('unconnected-') and not p['bottom'] and not rf(p['net']):by_net[p['net']].append(p)
targets={'C1':('U3','42'),'C4':('U3','42'),'C5':('U3','43'),'C6':('U3','43'),'C7':('U3','42'),'C8':('U1','2'),'C22':('U3','24'),'C30':('U5','10'),'C31':('U5','10'),'C32':('U5','22'),'C33':('U5','36'),'C34':('U5','47'),'C43':('U8','8'),'C80':('U10','B1'),'C81':('U10','J4')}
count=0
for net,ps in by_net.items():
 edges=sorted((math.dist(a['xy'],b['xy']),i,j) for i,a in enumerate(ps) for j,b in enumerate(ps) if j>i)
 parent=list(range(len(ps)))
 def root(i):
  while parent[i]!=i:i=parent[i]
  return i
 for dist,i,j in edges:
  if dist>5 or root(i)==root(j):continue
  a,b=ps[i],ps[j]
  if net in ['VIN','VDD_HOST_1V8','MODEM_IO_1V8']:
   if a['ref'] in targets and (b['ref'],b['num'])!=targets[a['ref']]:continue
   if b['ref'] in targets and (a['ref'],a['num'])!=targets[b['ref']]:continue
  width=.127
  if net=='VIN' and min(a['w'],a['h'],b['w'],b['h'])>=.4:width=.3
  if net=='/Power/U1_SW':width=.25
  for points in routes(a['xy'],b['xy']):
   if not safe_route(net,points,width):continue
   for start,end in zip(points,points[1:]):
    r=call('route_trace',{'start':dict(zip(['x','y'],start)),'end':dict(zip(['x','y'],end)),'layer':'F.Cu','width':width,'net':net});assert r.get('success'),r
    traces.append((net,LineString([start,end]),width))
   parent[root(i)]=root(j);count+=1
   call('save_project');print(frame('route',f"local {a['ref']}.{a['num']} to {b['ref']}.{b['num']}"),flush=True)
   break
print('Local routes',count)
