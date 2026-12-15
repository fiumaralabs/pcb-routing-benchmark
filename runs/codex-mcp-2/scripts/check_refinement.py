import json
from ops import call
p=json.load(open('placement.json'))
m={'C80':[.8,26.2,270],'C81':[.8,28.2,90],'R81':[7.3,27.2,90],'R80':[7.4,28.9,0],'C26':[24,12.6,0],'R73':[24.5,7,0],'R68':[26.5,10,180],'Y2':[28.3,12.3,0],'C34':[27,14.1,0],'C43':[28.6,14.1,0]}
json.dump(m,open('refinement.json','w'),indent=2)
r=call('check_courtyard_overlaps',{'refs':[r for r in p if r!='J20'],'positions':m});print(json.dumps(r,indent=2))
