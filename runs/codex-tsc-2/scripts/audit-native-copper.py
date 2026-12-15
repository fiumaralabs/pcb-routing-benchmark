import pcbnew,json,math,collections
from pathlib import Path
b=pcbnew.LoadBoard('out/c1.kicad_pcb');data=json.load(open('out/autorouter/rest-output.json'));names={str(n.GetNetname())for n in b.GetNetsByNetcode().values()};layer_ids={'top':pcbnew.F_Cu,'inner1':pcbnew.In1_Cu,'inner2':pcbnew.In2_Cu,'inner3':pcbnew.In3_Cu,'inner4':pcbnew.In4_Cu,'bottom':pcbnew.B_Cu};expected=collections.Counter();seen=set()
def point(p):return(pcbnew.FromMM(50+p['x']),pcbnew.FromMM(50-p['y']))
def resolve(name):
 name=data.get('connectionNetMap',{}).get(name,name)
 return name if name in names else max((n for n in names if n and name.startswith(n+'_')),key=len)
for t in data['traces']:
 net=resolve(t.get('net',t['connection_name']));prev=None
 for p in t['route']:
  if p['route_type']=='via':
   key=(net,round(p['x'],6),round(p['y'],6))
   if key not in seen:expected[('via',net,point(p),pcbnew.FromMM(p.get('via_diameter',.3)),pcbnew.FromMM(p.get('via_hole_diameter',.15)))]+=1;seen.add(key)
   prev=None
  elif p['route_type']=='wire':
   if prev and prev['layer']==p['layer'] and math.hypot(prev['x']-p['x'],prev['y']-p['y'])>1e-7:expected[('track',net,layer_ids[data.get('physicalLayerMap',{}).get(p['layer'],p['layer'])],tuple(sorted([point(prev),point(p)])),pcbnew.FromMM(prev['width']))]+=1
   prev=p
  else:prev=None
actual=collections.Counter()
for t in b.GetTracks():
 if isinstance(t,pcbnew.PCB_VIA):actual[('via',t.GetNetname(),(t.GetPosition().x,t.GetPosition().y),t.GetWidth(),t.GetDrillValue())]+=1
 else:actual[('track',t.GetNetname(),t.GetLayer(),tuple(sorted([(t.GetStart().x,t.GetStart().y),(t.GetEnd().x,t.GetEnd().y)])),t.GetWidth())]+=1
def ring(points):
 points=[p for i,p in enumerate(points)if i==0 or p!=points[i-1]]
 if len(points)>1 and points[0]==points[-1]:points=points[:-1]
 a=min(range(len(points)),key=lambda i:points[i]);f=points[a:]+points[:a];r=[f[0]]+list(reversed(f[1:]));return tuple(min(f,r))
def points(chain):return[(chain.CPoint(i).x,chain.CPoint(i).y)for i in range(chain.PointCount())]
ez=collections.Counter()
for p in json.load(open('out/autorouter/pours.json')):
 for s in p['shapes']:ez[(p['net'],layer_ids[p['layer']],ring([point(q)for q in s['outer_ring']['vertices']]),tuple(sorted(ring([point(q)for q in h['vertices']])for h in s['inner_rings'])))]+=1
az=collections.Counter()
for z in b.Zones():
 poly=z.Outline();az[(z.GetNetname(),z.GetLayer(),ring(points(poly.COutline(0))),tuple(sorted(ring(points(poly.CHole(0,j)))for j in range(poly.HoleCount(0)))))]+=1
result={'passed':expected==actual and ez==az,'native_tracks_and_vias':sum(expected.values()),'output_tracks_and_vias':sum(actual.values()),'missing_or_changed_copper_primitives':sum((expected-actual).values()),'extra_copper_primitives':sum((actual-expected).values()),'native_zone_shapes':sum(ez.values()),'output_zone_shapes':sum(az.values()),'zone_outlines_and_holes_match':ez==az,'method':'Exact integer-nanometre comparison of the native route and pour output after the documented coordinate/layer conversion, including per-segment widths and via deduplication; consecutive duplicate polygon vertices are normalized.'}
Path('native-copper-audit.json').write_text(json.dumps(result,indent=2));print(json.dumps(result))
