import json, sys
cj=json.load(open(sys.argv[1]))
src={e['source_component_id']:e['name'] for e in cj if e['type']=='source_component'}
comps=[e for e in cj if e['type']=='pcb_component']
placed=[(src[c['source_component_id']],round(c['center']['x'],2),round(c['center']['y'],2),c['rotation'],c['layer']) for c in comps if abs(c['center']['x'])+abs(c['center']['y'])>1e-6]
print('placed',len(placed)); print(placed)
srcport={e['source_port_id']:e for e in cj if e['type']=='source_port'}
ph=[e for e in cj if e['type']=='pcb_plated_hole']
print('plated holes', len(ph), [(e.get('port_hints'), round(e['x'],3), round(e['y'],3)) for e in ph[:3]])
sp=[e for e in cj if e['type']=='pcb_smtpad' and e.get('layer')=='bottom']
print('bottom smtpads', [(e.get('port_hints'), round(e['x'],3), round(e['y'],3)) for e in sp])
