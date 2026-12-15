from ops import call,frame
call('batch_move_components',{'moves':{'L1':{'x':4,'y':22.8,'rotation':180}},'save':True});frame('place','orient buck inductor')
routes=[('/Power/U1_SW',.3,[(7.2875,22.2),(6.15,22.2),(5.55,22.8)]),('VIN',.3,[(10.125,21.3),(9.6125,21.3),(8.7125,22.2)]),('VIN',.2,[(8.7125,22.2),(8.2,22.2),(7.7,21.7),(7.2875,21.7)]),('VDD_HOST_1V8',.5,[(2.45,22.8),(2.45,24.3),(7.025,24.3),(7.3,24.025)]),('VDD_HOST_1V8',.2,[(7.2875,22.7),(7.3,22.7125),(7.3,24.025)])]
for net,w,pts in routes:
 for a,b in zip(pts,pts[1:]):call('route_trace',{'net':net,'start':{'x':a[0],'y':a[1]},'end':{'x':b[0],'y':b[1]},'width':w,'layer':'F.Cu'})
 call('save_board',{});frame('route','buck local '+net)
