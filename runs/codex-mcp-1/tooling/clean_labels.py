import json
from call import call
from frame import frame
plan=json.load(open('tooling/placement.json'))
for ref,at in plan.items():
 for field in ['reference','value']:
  r=call('move_footprint_text',{'reference':ref,'field':field,'x':at[0],'y':at[1],'rotation':0,'layer':'F.Fab','visible':field=='reference'})
  assert r.get('success'),r
call('save_project')
print(frame('place','all groups placed; fabrication labels centered'))
