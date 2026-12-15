import json,collections,sys
r=json.load(open('drc.json'))
print('violations',collections.Counter((v['type'],v['severity']) for v in r['violations']))
for v in [v for v in r['violations'] if v['severity']=='error'][:6]:print(v['description'],[i['description'] for i in v['items']])
if r['unconnected_items']:
 u=collections.Counter()
 for v in r['unconnected_items']:
  u[v['items'][0]['description'].split('[')[-1].split(']')[0]]+=1
 print('unconnected',len(r['unconnected_items']),u.most_common(6))
