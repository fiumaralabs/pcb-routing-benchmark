import json,math,sys
parts=json.load(open('input-geometry.json'));rf=[n['pattern'] for n in json.load(open('hardware/c1/c1.kicad_pro'))['net_settings']['netclass_patterns'] if n['netclass']=='RF50']
for attempt in sys.argv[1:]:
 pos={p['componentId']:p for p in json.load(open(f'attempts/{attempt}/placement.json'))};nets={n:[] for n in rf}
 for f in parts:
  if f['ref'] not in pos:continue
  q=pos[f['ref']];a=math.radians(q.get('ccwRotationDegrees',q['ccwRotationOffset']))
  for p in f['pads']:
   if p['net'] in nets:nets[p['net']].append((q['center']['x']+p['offset']['x']*math.cos(a)-p['offset']['y']*math.sin(a),q['center']['y']+p['offset']['x']*math.sin(a)+p['offset']['y']*math.cos(a)))
 print(attempt, {n.split('/')[-1]:round(sum(math.dist(p[0],x) for x in p[1:]),2) for n,p in nets.items()})
