import json,sys,collections
data=json.load(open(sys.argv[1]))
e=data['violations']
print({k:len(v) for k,v in data.items() if isinstance(v,list)},collections.Counter((p['severity'],p['type']) for p in e))
for v in e[:14]:print(v['type'],v['description'],', '.join(i['description']+' '+str(i['pos']) for i in v['items']))
