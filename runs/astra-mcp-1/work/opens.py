import json,collections,re,sys
report=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'tmp/check.json'))
def nn(s):return s.split('[')[1].split(']')[0].split('/')[-1] if '[' in s else '?'
def label(t):
 s=t['description']
 if 'pad ' in s.lower() and ' of ' in s:return s.split(' of ')[-1].split(' ')[0]+'.'+s.split(' [')[0].split(' ')[-1]
 return s.split(' ')[0]+str(tuple(t['pos'].values()))
by=collections.defaultdict(list)
for entry in report['unconnected_items']:
 a,b=entry['items'];by[nn(a['description'])].append(label(a)+' - '+label(b))
for n,p in by.items():
 print(n,len(p),' '.join(p) if len(p)<12 or len(sys.argv)>2 else '')
for net in ('/MODEM_USB_DP','/MODEM_USB_DN'):
 import math
 print(net,sum(math.hypot(X-x,Y-y) for n,_,x,y,X,Y,w,h in json.load(open('measured.json'))[1] if n==net))
