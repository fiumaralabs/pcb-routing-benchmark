import json,sys,collections
f=json.load(open("work/drc.json"))
print('Unconnected',len(f['unconnected_items']),'parity',len(f['schematic_parity']),'violations',collections.Counter(x['type'] for x in f['violations']))
def show(x):
    print(x['description'][:150],end='  ')
    print(' '.join("{} ({:.4f},{:.4f})".format(a['description'].split(' on ')[0],a['pos']['x']-100,a['pos']['y']-75) for a in x['items']))
for x in f['violations'][:80]:
 if x['type']!='via_dangling' or '-v' in sys.argv:show(x)
if '-u' in sys.argv:
 for x in f['unconnected_items']:
    if '-g' not in sys.argv and 'GND' in str(x):continue
    show(x)
