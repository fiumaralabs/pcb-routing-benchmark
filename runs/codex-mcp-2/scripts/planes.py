from ops import call,frame
for layer,net,cl in [('F.Cu','GND',.15),('In1.Cu','GND',.1),('In4.Cu','GND',.1),('B.Cu','GND',.1),('In3.Cu','VDD_HOST_1V8',.1)]:
 print(call('add_copper_pour',{'layer':layer,'net':net,'clearance':cl,'minWidth':.1,'padConnection':'solid','outline':[{'x':.25,'y':.25},{'x':32.75,'y':.25},{'x':32.75,'y':30.75},{'x':.25,'y':30.75}]}),flush=True)
 call('save_board',{});frame('pour',layer+' '+net)
print(call('add_gnd_stitching_vias',{'strategies':['grid','around_refs'],'spacing':3.0,'densifyRefs':['U3','U5','U10','J1','J2','J10'],'densifyRadius':1,'maxVias':100,'viaSize':.3,'viaDrill':.15,'clearance':.1,'edgeMargin':.65}),flush=True)
call('save_board',{});frame('pour','ground stitching')
print(call('refill_zones',{}),flush=True)
call('save_board',{});frame('pour','filled reference planes')
