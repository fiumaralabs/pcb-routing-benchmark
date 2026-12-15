from ops import call,frame
routes=[('/Modem and SIM/LTE_ANT',[(2.3,5.325),(6.775,5.325),(7.4,4.7)]),('/GNSS/GNSS_ANT',[(5.9,26),(8.975,26)]),
('/Host and flash/HOST_RF',[(27.2,21.2375),(27.2,22.6)]),
('/Host and flash/RF_MATCH1',[(27.2,23.2),(27.2,23.4),(27.2,24.15)]),
('/Host and flash/RF_MATCH1',[(26.2,23.4),(27.2,23.4)]),
('/Host and flash/RF_MATCH2',[(27.2,24.75),(27.2,24.9),(27.2,25.7)]),
('/Host and flash/RF_MATCH2',[(26.2,24.9),(27.2,24.9)]),
('/Host and flash/BLE_UFL',[(27.2,26.3),(27.2,26.4),(27.2,26.475),(26.1,27.575)]),
('/Host and flash/BLE_UFL',[(26.2,26.4),(27.2,26.4)])]
for net,pts in routes:
 for a,b in zip(pts,pts[1:]):
  print(call('route_trace',{'net':net,'start':{'x':a[0],'y':a[1]},'end':{'x':b[0],'y':b[1]},'layer':'F.Cu','width':.199}))
  call('save_board',{})
  frame('route',net)
