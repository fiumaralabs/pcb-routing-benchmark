# usage: drcsum.py drc.json [types-to-list...]  -> counts + details of errors (or listed types)
import json, sys, collections
d = json.load(open(sys.argv[1])); want = sys.argv[2:]
c = collections.Counter((v['type'], v['severity']) for v in d['violations'])
print(dict(c)); print('unconnected', len(d['unconnected_items']), 'parity', len(d.get('schematic_parity', [])))
for v in d['violations']:
    if (v['type'] in want) if want else v['severity'] == 'error':
        print(v['type'], '|', v['description'][:90], '|', [(i['description'][:60], round(i['pos']['x'], 3), round(i['pos']['y'], 3)) for i in v['items']])
if 'unconnected' in want:
    for v in d['unconnected_items']:
        print('UNC', [(i['description'][:70], round(i['pos']['x'], 3), round(i['pos']['y'], 3)) for i in v['items']])
