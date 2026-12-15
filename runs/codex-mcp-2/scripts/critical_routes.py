import json,re
from ops import call,frame
call('batch_move_components',{'moves':{'Y2':{'x':28.1,'y':12.3,'rotation':180}},'save':True});frame('place','orient low frequency crystal to face host pins')
paths=[('/Host and flash/HOST_XC1',.127,[(28.4,21.2375),(28.4,21.95),(28.79,22.34),(28.79,23.84),(29.45,24.5)]),('/Host and flash/HOST_XC2',.1,[(28.8,21.2375),(28.8,21.8),(29.4,22.4),(30,22.4),(30,25.2),(30.55,25.75),(30.55,25.9)]),('/Host and flash/HOST_XL1',.127,[(29.2,15.3625),(29.2,14.7),(29.6,14.3),(29.6,13.3),(29.35,13.05),(29.35,12.3)]),('/Host and flash/HOST_XL2',.127,[(28.8,15.3625),(28.8,15),(27.8,14),(27.8,13.7),(26.85,12.75),(26.85,12.3)])]
for net,w,pts in paths:
 for a,b in zip(pts,pts[1:]):call('route_trace',{'net':net,'start':{'x':a[0],'y':a[1]},'end':{'x':b[0],'y':b[1]},'width':w,'layer':'F.Cu'})
 call('save_board',{});frame('route','crystal '+net)
p=json.load(open('placement.json'));p['Y2']=[28.1,12.3,180];json.dump(p,open('placement.json','w'),indent=2)
