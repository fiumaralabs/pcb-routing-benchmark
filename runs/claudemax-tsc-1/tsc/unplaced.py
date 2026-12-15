import json, sys
cj=json.load(open(sys.argv[1]))
src={e['source_component_id']:e['name'] for e in cj if e['type']=='source_component'}
print('unplaced:', [src[c['source_component_id']] for c in cj if c['type']=='pcb_component' and c.get('position_mode')!='relative_to_group_anchor' and abs(c['center']['x'])<1e-3 and abs(c['center']['y'])<0.6])
