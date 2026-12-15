import json,sys,math
from call import call
from frame import frame
plan=json.load(open('tooling/placement.json'))
moves={'J1':[4.9,2.9,0],'C3':[6.8,28.3,0],'C25':[9.7,28.75,90],'C26':[12.55,28.75,90],'Y1':[27.6,14.95,0],'FB2':[27.4,12.2,0],'C33':[29.65,16.4,90]}
geo=json.load(open('tooling/board-geometry.json'))
# Remove only supply tracks touching the capacitor being moved.
for t in geo['traces']:
 if t['net']=='VDD_HOST_1V8' and t['layer']=='F.Cu' and any(abs(p[0]-28.43)<.35 and abs(p[1]-15.7)<.3 for p in [t['start'],t['end']]):
  print(call('delete_trace',{'traceUuid':t['uuid']}))
for net in ['/Modem and SIM/LTE_ANT','/SIM1_IO','/SIM1_VOUT','/Host and flash/HOST_XC1','/Host and flash/HOST_XC2','/Host and flash/HOST_DECA','/Host and flash/HOST_DECD']:
 print(call('delete_trace',{'net':net,'includeVias':True}))
for ref,at in moves.items():
 print(call('batch_move_components',{'moves':{ref:{'x':at[0],'y':at[1],'rotation':at[2]}},'save':True}))
 plan[ref]=at
 print(frame('place','keep-in and crystal correction '+ref),flush=True)
json.dump(plan,open('tooling/placement.json','w'),indent=2)
