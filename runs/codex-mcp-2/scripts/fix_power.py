from ops import call,frame
for net in ['VIN','VDD_HOST_1V8']:call('delete_trace',{'net':net})
routes=[('VIN',.3,[(10.125,21.3),(10.125,21.6),(9.525,22.2),(8.7125,22.2)]),('VIN',.2,[(8.7125,22.2),(8.2,22.2),(7.7,21.7),(7.2875,21.7)]),('VDD_HOST_1V8',.5,[(2.45,22.8),(1.7,22.8)]),('VDD_HOST_1V8',.2,[(7.2875,22.7),(7.3,22.7125),(7.3,24.025)])]
for net,w,pts in routes:
 for a,b in zip(pts,pts[1:]):call('route_trace',{'net':net,'start':{'x':a[0],'y':a[1]},'end':{'x':b[0],'y':b[1]},'width':w,'layer':'F.Cu'})
call('add_via',{'net':'VDD_HOST_1V8','position':{'x':1.7,'y':22.8},'viaType':'through'})
call('save_board',{});frame('route','correct buck pad escapes')
call('refill_zones',{});call('save_board',{});frame('pour','power plane connection')
