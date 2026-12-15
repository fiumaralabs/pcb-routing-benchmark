import json,re
from ops import call,frame
net='/Host and flash/HOST_XL2'
call('delete_trace',{'net':net})
pts=[(28.8,15.3625),(28.8,14.425),(27.8,14.425),(27.8,13.7),(26.85,12.75),(26.85,12.3)]
for a,b in zip(pts,pts[1:]):call('route_trace',{'net':net,'start':{'x':a[0],'y':a[1]},'end':{'x':b[0],'y':b[1]},'width':.127,'layer':'F.Cu'})
call('save_board',{});frame('route','clear clock track above host fanout row')
report=json.load(open('logs/drc-route1.json'));pins=set()
for v in report['unconnected_items']:
 for z in v['items']:
  m=re.search(r'Pad (\d+) .* of U5 ',z['description'])
  if m:pins.add(m[1])
D=next(f for f in json.load(open('geometry.json')) if f['ref']=='U5')
for pad in D['pads']:
 if pad['n'] not in pins or any(s in pad['net'] for s in ['HOST_XC','HOST_XL']):continue
 x=round(27-pad['dy'],5);y=round(18.3+pad['dx'],5)
 if x<24.1:vx,vy=23.4,y
 elif x>29.9:vx,vy=30.6,y
 elif y<15.4:vx,vy=x,14.8
 else:vx,vy=x,21.8
 call('route_trace',{'net':pad['net'],'start':{'x':x,'y':y},'end':{'x':vx,'y':vy},'width':.127,'layer':'F.Cu'})
 call('add_via',{'net':pad['net'],'position':{'x':vx,'y':vy},'viaType':'through'})
 call('save_board',{});frame('route','host escape U5.'+pad['n'])
 print(pad['n'],pad['net'],vx,vy,flush=True)
call('refill_zones',{});call('save_board',{});frame('pour','refill host escape vias')
