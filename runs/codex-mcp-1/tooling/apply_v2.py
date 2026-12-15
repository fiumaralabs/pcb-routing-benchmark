import json
from call import call
from frame import frame
old=json.load(open('tooling/placement-v1.json'));new=json.load(open('tooling/placement.json'))
for n in ['HOST_RF','RF_MATCH1','RF_MATCH2','BLE_UFL']:
 print(call('delete_trace',{'net':'/Host and flash/'+n,'includeVias':True}))
for ref,at in new.items():
 if at==old[ref]:continue
 r=call('batch_move_components',{'moves':{ref:{'x':at[0],'y':at[1],'rotation':at[2]}},'save':True});assert r.get('success'),r
 print(frame('place','shorten host power loop: '+ref),flush=True)
