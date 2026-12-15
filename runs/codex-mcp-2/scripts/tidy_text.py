import json
from ops import call,frame
for i,r in enumerate(json.load(open('placement.json'))):
 call('move_footprint_text',{'reference':r,'field':'reference','layer':'F.Fab'})
 if i%10==9:
  call('save_board',{});frame('place','reference labels to assembly layer')
call('save_board',{});frame('place','assembly reference labels complete')
