import json
from call import call
from frame import frame
plan=json.load(open('tooling/placement.json'))
for ref,at in plan.items():
 r=call('batch_move_components',{'moves':{ref:{'x':at[0],'y':at[1],'rotation':at[2],'layer':'F.Cu'}},'save':True})
 assert r.get('success'),r
 print(frame('place','place '+ref),flush=True)
