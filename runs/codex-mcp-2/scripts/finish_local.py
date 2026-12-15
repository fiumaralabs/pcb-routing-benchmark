import json
from ops import call,frame
for uid in ['26b3b87a-576a-4c5e-b1ef-ef5e919dde79','2f6c60cf-b2f0-4bd8-b17c-867d5343a8aa']:call('delete_trace',{'traceUuid':uid})
call('delete_trace',{'net':'VDD_HOST_1V8','includeVias':True})
m={'C33':[28.3,23.05,270],'C43':[28.3,24.55,270]}
for r,(x,y,a) in m.items():call('batch_move_components',{'moves':{r:{'x':x,'y':y,'rotation':a}},'save':True})
p=json.load(open('placement.json'));p.update(m);json.dump(p,open('placement.json','w'),indent=2)
frame('place','tighten final host decoupling cluster')
paths=[('/Host and flash/HOST_XC1',[(28.4,21.2375),(28.4,21.9),(28.05,22.25),(27.9,22.25),(27.9,25.2),(29,25.2),(29.45,24.75),(29.45,24.5)]),('/Host and flash/HOST_XC2',[(28.8,21.2375),(28.8,21.8),(28.79,21.81),(28.79,23.8),(30,23.8),(30,25.2),(30.55,25.75),(30.55,25.9)])]
for net,pts in paths:
 call('delete_trace',{'net':net})
 for a,b in zip(pts,pts[1:]):call('route_trace',{'net':net,'start':{'x':a[0],'y':a[1]},'end':{'x':b[0],'y':b[1]},'width':.1,'layer':'F.Cu'})
 call('save_board',{});frame('route','crystal route outside inductor body '+net)
for net,a,v in [('/Host and flash/HOST_MODEM_STATUS',(25.2,15.3625),(25.2,14.8)),('/Host and flash/HOST_DECA',(28,21.2375),(28,21.8)),('/Host and flash/FLASH_MISO',(24.0625,17.7),(23.2,17.7))]:
 call('route_trace',{'net':net,'start':{'x':a[0],'y':a[1]},'end':{'x':v[0],'y':v[1]},'width':.127,'layer':'F.Cu'})
 call('add_via',{'net':net,'position':{'x':v[0],'y':v[1]}})
 call('save_board',{});frame('route','last host escape '+net)
for a,b,w in [((2.45,22.8),(1.7,22.8),.5),((7.2875,22.7),(7.3,22.7125),.2),((7.3,22.7125),(7.3,24.025),.2)]:call('route_trace',{'net':'VDD_HOST_1V8','start':{'x':a[0],'y':a[1]},'end':{'x':b[0],'y':b[1]},'width':w,'layer':'F.Cu'})
call('add_via',{'net':'VDD_HOST_1V8','position':{'x':1.7,'y':22.8}})
call('add_via',{'net':'GND','position':{'x':28.7,'y':24.85}})
call('refill_zones',{});call('save_board',{});frame('pour','refill final local changes')
