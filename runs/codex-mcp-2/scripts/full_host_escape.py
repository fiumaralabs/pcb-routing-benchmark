import json
from ops import call,frame
preserve={'/Modem and SIM/LTE_ANT','/GNSS/GNSS_ANT','/Host and flash/HOST_RF','/Host and flash/RF_MATCH1','/Host and flash/RF_MATCH2','/Host and flash/BLE_UFL','/Power/U1_SW','/Host and flash/HOST_XC1','/Host and flash/HOST_XC2','/Host and flash/HOST_XL1','/Host and flash/HOST_XL2'}
nets={z['net'] for f in json.load(open('geometry.json')) for z in f['pads'] if z['net'] and not z['net'].startswith('unconnected')}
for net in sorted(nets-preserve):call('delete_trace',{'net':net,'includeVias':net!='GND'})
call('save_board',{});frame('route','clear signal routes for complete host escapes')
net='/Host and flash/HOST_XC1';call('delete_trace',{'net':net})
pts=[(28.4,21.2375),(28.4,21.9),(28.05,22.25),(27.9,22.25),(27.9,25.3),(28.95,25.3),(29.45,24.8),(29.45,24.5)]
for a,b in zip(pts,pts[1:]):call('route_trace',{'net':net,'start':{'x':a[0],'y':a[1]},'end':{'x':b[0],'y':b[1]},'width':.1,'layer':'F.Cu'})
D=next(f for f in json.load(open('geometry.json')) if f['ref']=='U5');banks={k:[] for k in ['top','left','bottom','right']}
for z in D['pads']:
 if not z['n'] or z['net']=='GND' or z['net'] in preserve:continue
 x=round(27-z['dy'],5);y=round(18.3+z['dx'],5);odd=int(z['n'])%2
 if x<24.1:bank='left';vx,vy=23.4 if odd else 23.2,y
 elif x>29.9:bank='right';vx,vy=30.62 if odd else 30.46,y
 elif y<15.4:bank='top';vx,vy=x,14.8 if odd else 14.6
 else:bank='bottom';vx,vy=x,21.8 if odd else 22.0
 banks[bank].append((z,x,y,vx,vy))
for bank,parts in banks.items():
 for z,x,y,vx,vy in parts:
  call('route_trace',{'net':z['net'],'start':{'x':x,'y':y},'end':{'x':vx,'y':vy},'width':.127,'layer':'F.Cu'})
  call('add_via',{'net':z['net'],'position':{'x':vx,'y':vy}})
 call('save_board',{});frame('route','complete host '+bank+' escapes')
routes=[('VIN',.3,[(10.125,21.3),(10.125,21.6),(9.525,22.2),(8.7125,22.2)]),('VIN',.2,[(8.7125,22.2),(8.2,22.2),(7.7,21.7),(7.2875,21.7)]),('VDD_HOST_1V8',.5,[(2.45,22.45),(1.7,22.45)]),('VDD_HOST_1V8',.2,[(7.2875,22.7),(7.3,22.7125),(7.3,24.025)])]
for net,w,pts in routes:
 for a,b in zip(pts,pts[1:]):call('route_trace',{'net':net,'start':{'x':a[0],'y':a[1]},'end':{'x':b[0],'y':b[1]},'width':w,'layer':'F.Cu'})
call('add_via',{'net':'VDD_HOST_1V8','position':{'x':1.7,'y':22.45}})
call('refill_zones',{});call('save_board',{});frame('pour','complete host escape ground and power references')
