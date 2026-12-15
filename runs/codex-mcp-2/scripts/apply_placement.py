import json
from ops import call,frame
p=json.load(open('placement.json'))
for i,(ref,(x,y,a)) in enumerate(p.items(),1):
 if ref=='J20':continue
 call('batch_move_components',{'moves':{ref:{'x':x,'y':y,'rotation':a,'layer':'F.Cu'}},'save':True})
 frame('place','place '+ref,i)
 print(i,ref,flush=True)
