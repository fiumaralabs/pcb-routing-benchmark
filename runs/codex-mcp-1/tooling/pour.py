from call import call
from frame import frame
for layer,net,x1,x2 in [('In1.Cu','GND',0,33),('In4.Cu','GND',0,33),('F.Cu','GND',0,33),('B.Cu','GND',0,33),('In3.Cu','VIN',0,7),('In3.Cu','VDD_HOST_1V8',7.3,33)]:
 r=call('add_zone',{'layer':layer,'net':net,'points':[{'x':x1,'y':0},{'x':x2,'y':0},{'x':x2,'y':31},{'x':x1,'y':31}],'unit':'mm','clearance':.15,'minWidth':.1,'padConnection':'solid'});assert r.get('success'),r
 call('save_project');print(frame('pour',layer+' '+net),flush=True)
print(call('refill_zones'),flush=True)
print(frame('pour','filled ground and split power planes'))
