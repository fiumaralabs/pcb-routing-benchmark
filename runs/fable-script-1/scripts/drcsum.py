"""summarise a kicad-cli DRC json. usage: drcsum.py drc.json [type-to-list ...]"""
import json, sys, collections
d = json.load(open(sys.argv[1]))
c = collections.Counter((v['severity'], v['type']) for v in d.get('violations', []))
print('violations', sorted(c.items()), '| unconnected', len(d.get('unconnected_items', [])), '| parity', len(d.get('schematic_parity', [])))
show = sys.argv[2:]
for k in ('violations', 'unconnected_items', 'schematic_parity'):
    for v in d.get(k, []):
        if v['type'] in show or k in show:
            print(v['type'], '|', v['description'][:70], '|', ' ; '.join(f"{i['description'][:60]} @({i['pos']['x']-100:.2f},{i['pos']['y']-100:.2f})" for i in v['items']))
