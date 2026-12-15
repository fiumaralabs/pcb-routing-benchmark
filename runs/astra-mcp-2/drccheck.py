import json,sys,collections
d=json.load(open(sys.argv[1]))
print(len(d['unconnected_items']),'unconnected',len(d['schematic_parity']),'parity',collections.Counter((a['type'],a['severity']) for a in d['violations']))
def it(r):
 p=r['pos']
 return r['description']+' '+str((round(p['x']-100,4),round(p['y']-90,4)))
for a in d['violations'][:60]:
 print(a['type'],a['description'],' '.join(it(r) for r in a['items']))
if len(sys.argv)>2:
 for a in d['unconnected_items']:
  print(' + '.join(it(r) for r in a['items']))
