import json, sys, collections
d = json.load(open(sys.argv[1]))
v = d['violations']
print('errors', sum(x['severity'] == 'error' for x in v), 'warnings', sum(x['severity'] == 'warning' for x in v),
      'unconnected', len(d['unconnected_items']), 'parity', len(d['schematic_parity']))
print(' ', dict(collections.Counter(f"{x['type']}/{x['severity'][0]}" for x in v).most_common()))
