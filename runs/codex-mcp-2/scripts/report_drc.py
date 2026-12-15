import json,collections,sys
p=json.load(open(sys.argv[1]));print('unconnected',len(p['unconnected_items']),'parity',len(p['schematic_parity']));print(collections.Counter((v['severity'],v['type']) for v in p['violations']))
seen=set()
for v in p['violations']:
 k=(v['description'],tuple(sorted(i['uuid'] for i in v['items'])))
 if k not in seen:print(json.dumps(v));seen.add(k)
for v in p['unconnected_items']:print(' | '.join(z['description']+' '+str(z['pos']) for z in v['items']))
