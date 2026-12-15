from ops import call,frame
net='/Carrier pads/CARRIER_UART_RX'
call('delete_trace',{'traceUuid':'4a1671a8-c36c-4dfe-9e25-a84fcd9d93cc'})
pts=[(29.7935,23.6703),(29.2,23.6703),(28.7297,23.2),(27.8703,23.2),(27.4,23.6703),(22.8568,23.6703)]
for a,b in zip(pts,pts[1:]):call('route_trace',{'net':net,'layer':'In2.Cu','width':.1,'start':{'x':a[0],'y':a[1]},'end':{'x':b[0],'y':b[1]}})
call('add_via',{'net':'GND','position':{'x':28.3,'y':23.72}})
call('route_trace',{'net':'GND','layer':'F.Cu','width':.2,'start':{'x':28.3,'y':23.37},'end':{'x':28.3,'y':23.72}})
call('save_board',{})
frame('route','Stitch C33 ground island; detour inner UART trace around return via')
for ref,a,b in [('C41',(25.58,24.9),(25.08,25.1)),('C42',(25.58,26.4),(25.08,26.4))]:
 call('add_via',{'net':'GND','position':{'x':b[0],'y':b[1]}})
 call('route_trace',{'net':'GND','layer':'F.Cu','width':.2,'start':{'x':a[0],'y':a[1]},'end':{'x':b[0],'y':b[1]}})
 call('save_board',{});frame('route','Local RF shunt ground return '+ref)
for uuid in ['b5d76917-bf58-4b10-89cf-a557fc7ed7cf','55c7cbec-3c73-4375-ab87-19b5ef90e137','04ff8ceb-ea93-4e0a-ad98-18d3bbbc5977','1dbee24e-effc-4c88-b113-acf9af877f43','fe1174d0-2609-4fa4-84bb-cb6e9355e5d1','57d91d1a-d34e-40e6-bdbc-413c6f59579d','c19eb89d-cd5a-4f00-971c-641562ab0f7c']:
 call('delete_trace',{'traceUuid':uuid})
call('save_board',{});frame('route','Remove six unused vias and a dangling VIN stub')
print(call('refill_zones',{}));call('save_board',{});frame('pour','Final ground and host power refill')
