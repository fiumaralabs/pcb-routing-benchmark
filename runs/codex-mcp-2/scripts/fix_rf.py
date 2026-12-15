from ops import call,frame
for net,pts in [('/Modem and SIM/LTE_ANT',[(2.3,5.325),(2.3,6.05),(4.6,6.05),(5.95,4.7),(7.4,4.7)]),('/Host and flash/BLE_UFL',[(27.2,26.3),(27.2,26.4),(26.2,26.4),(26.1,26.5),(26.1,27.575)])]:
 call('delete_trace',{'net':net})
 for a,b in zip(pts,pts[1:]):
  call('route_trace',{'net':net,'start':{'x':a[0],'y':a[1]},'end':{'x':b[0],'y':b[1]},'width':.199,'layer':'F.Cu'})
 call('save_board',{});frame('route','RF connector escape '+net)
