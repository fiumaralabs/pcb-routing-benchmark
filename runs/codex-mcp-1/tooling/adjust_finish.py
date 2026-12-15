import json
from call import call
from frame import frame
j=json.load(open('logs/adjust-drc.json'))
uuids=set()
for v in j['violations']:
 for i in v['items']:
  if i['description'].startswith('Via [GND]'):uuids.add(i['uuid'])
for uuid in uuids:print(call('delete_trace',{'traceUuid':uuid}))
for net in ['/Host and flash/HOST_DCC','/SIM1_RST','/Host and flash/RF_MATCH1','/Host and flash/RF_MATCH2','/Host and flash/BLE_UFL']:
 print(call('delete_trace',{'net':net,'includeVias':True}))
plan=json.load(open('tooling/placement.json'))
moves={'C40':[30.1,15.55,90],'C41':[30.1,14.0,90],'C42':[30.55,12.8,180],'C33':[29.95,16.75,0]}
for r,p in moves.items():
 print(call('batch_move_components',{'moves':{r:{'x':p[0],'y':p[1],'rotation':p[2]}},'save':True}));plan[r]=p
json.dump(plan,open('tooling/placement.json','w'),indent=2)
print(frame('place','final host crystal and bypass clearances'))
