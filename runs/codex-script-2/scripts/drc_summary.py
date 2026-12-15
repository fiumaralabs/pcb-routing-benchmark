import json,collections,sys
p=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'drc.json'))
print('unconnected',len(p['unconnected_items']),'parity',len(p.get('schematic_parity',[])))
print(collections.Counter((x['type'],x['severity']) for x in p['violations']))
seen=set()
for x in p['violations']:
 key=(x['type'],tuple(sorted(i['uuid'] for i in x['items'])))
 if key not in seen and len(seen)<35: print(x);seen.add(key)
for x in p['unconnected_items'][:20]:print(x)
