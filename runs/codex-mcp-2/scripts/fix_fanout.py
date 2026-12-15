import json,re
from ops import call,frame
call('batch_move_components',{'moves':{'C43':{'x':29.2,'y':28.2,'rotation':180}},'save':True});frame('place','clear low frequency clock escape corridor')
p=json.load(open('placement.json'));p['C43']=[29.2,28.2,180];json.dump(p,open('placement.json','w'),indent=2)
net='/Host and flash/HOST_XL2';call('delete_trace',{'net':net})
pts=[(28.8,15.3625),(28.8,13.65),(27.3,13.65),(26.85,13.2),(26.85,12.3)]
for a,b in zip(pts,pts[1:]):call('route_trace',{'net':net,'start':{'x':a[0],'y':a[1]},'end':{'x':b[0],'y':b[1]},'width':.127,'layer':'F.Cu'})
call('save_board',{});frame('route','crystal route outside escape vias')
report=json.load(open('logs/drc-route1.json'));pins=set()
for v in report['unconnected_items']:
 for z in v['items']:
  m=re.search(r'Pad (\d+) .* of U5 ',z['description'])
  if m:pins.add(m[1])
D=next(f for f in json.load(open('geometry.json')) if f['ref']=='U5')
banks={k:[] for k in ['top','left','bottom','right']}
for z in D['pads']:
 if z['n'] not in pins or any(s in z['net'] for s in ['HOST_XC','HOST_XL']):continue
 x=round(27-z['dy'],5);y=round(18.3+z['dx'],5);odd=int(z['n'])%2
 if x<24.1:bank='left';vx,vy=23.4 if odd else 23.2,y
 elif x>29.9:bank='right';vx,vy=30.62 if odd else 30.46,y
 elif y<15.4:bank='top';vx,vy=x,14.8 if odd else 14.6
 else:bank='bottom';vx,vy=x,21.8 if odd else 22.0
 banks[bank].append((z,x,y,vx,vy))
for bank,parts in banks.items():
 for z,x,y,vx,vy in parts:
  call('delete_trace',{'net':z['net'],'includeVias':True})
  call('route_trace',{'net':z['net'],'start':{'x':x,'y':y},'end':{'x':vx,'y':vy},'width':.127,'layer':'F.Cu'})
  call('add_via',{'net':z['net'],'position':{'x':vx,'y':vy},'viaType':'through'})
 call('save_board',{});frame('route','stagger host '+bank+' escapes')
call('refill_zones',{});call('save_board',{});frame('pour','refill staggered host escapes')
