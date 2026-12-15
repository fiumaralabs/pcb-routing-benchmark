import sys,json,collections
v=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'tmp/check.json'))
print('violations',collections.Counter(i['severity']+':'+i['type'] for i in v['violations']))
print('unconnected',len(v['unconnected_items']),'parity',len(v['schematic_parity']))
for i in v['violations']:
 if len(sys.argv)<3 and i['severity']!='error':continue
 print(i['type'],i['description'], ' '.join(j['description']+' '+str(tuple(j['pos'].values())) for j in i['items']))
