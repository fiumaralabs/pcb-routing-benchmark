"""Cross-check exported routing geometry and movable component locations. Run with KiCad Python."""
from pathlib import Path
import math,json,hashlib,shutil,tempfile
import pcbnew as pcb,wx
app=wx.App(False)
S=Path(__file__).resolve().parent
runs=S.parent/'runs'
sources={
 'astra-tsc-1':'tscircuit.json','astra-tsc-2':'solution.json',
 'claudemax-tsc-1':'out-tsc/final_tscircuit_export.kicad_pcb',
 'claudemax-tsc-2':'work/runs/z3p/tscircuit_export.kicad_pcb',
 'codex-tsc-1':'attempts/balanced8/five-ground1/route-output-physical.json',
 'codex-tsc-2':'out/autorouter/rest-output.json',
 'fable-tsc-1':'work/d6.json','fable-tsc-2':'work/runs/q5/circuit.json'}
layers=dict(top='F.Cu',bottom='B.Cu',**{f'inner{i}':f'In{i}.Cu' for i in range(1,5)})
def xy(p):return (p.x/1e6,p.y/1e6)
def line(l,a,b,w):return (l,*a,*b,w)
def extract(board):
 out=[]
 for t in board.GetTracks():
  if isinstance(t,pcb.PCB_VIA):out.append(('via',*xy(t.GetPosition()),t.GetWidth(pcb.F_Cu)/1e6,t.GetDrillValue()/1e6))
  else:out.append(line(board.GetLayerName(t.GetLayer()),xy(t.GetStart()),xy(t.GetEnd()),t.GetWidth()/1e6))
 return out
def compare(ref,actual):
 bins={}
 for t in actual:bins.setdefault((t[0],round(t[1]*100)),[]).append(t)
 bad=[]
 for s in ref:
  for k in (0,-1,1):
   options=bins.get((s[0],round(s[1]*100)+k),[])
   hit=next((v for v in options if all(abs(a-b)<.000003 for a,b in zip(s[1:],v[1:]))),None)
   if hit is not None:
    options.remove(hit)
    break
  else:bad.append(s)
 return bad,[v for vs in bins.values() for v in vs]
def pad_centers(fp):return [xy(p.GetBoundingBox().Centre()) for p in fp.Pads() if p.IsOnLayer(pcb.F_Cu)]
def center(p):
 if 'x' in p:return p
 return {k:(max(z[k] for z in p['points'])+min(z[k] for z in p['points']))/2 for k in ('x','y')}
def load_board(path):
 with tempfile.TemporaryDirectory(dir=S/'tmp') as tmp:
  copy=Path(tmp)/path.name
  shutil.copyfile(path,copy)
  return pcb.LoadBoard(str(copy))
def audit(name,src):
 folder=runs/name
 def read(p):return json.loads((folder/p).read_bytes())
 board=load_board(folder/'out/c1.kicad_pcb')
 actual=extract(board)
 fps={f.GetReference():f for f in board.GetFootprints() if f.GetReference()!='J20'}
 x0,y0=xy(board.FindFootprintByReference('J20').GetPosition())
 def world(p):return (x0+p['x'],y0-p['y'])
 pos={}
 expected=[]
 if src.endswith('.kicad_pcb'):
  original=load_board(folder/src)
  expected=extract(original)
  pos={r:pad_centers(original.FindFootprintByReference(r)) for r in fps}
 else:
  data=read(src)
  if name.startswith('fable'):
   comps={x['source_component_id']:x['name'] for x in data if x['type']=='source_component'}
   refs={x['pcb_component_id']:comps[x['source_component_id']] for x in data if x['type']=='pcb_component'}
   for p in data:
    if p['type']=='pcb_smtpad':pos.setdefault(refs[p['pcb_component_id']],[]).append(world(center(p)))
    if p['type']=='pcb_via':expected.append(('via',*world(p),p['outer_diameter'],p['hole_diameter']))
   data={'traces':[t for t in data if t['type']=='pcb_trace']}
  elif name=='codex-tsc-1':
   pos={r:world(p) for r,p in read('attempts/balanced8/placement.json').items()}
   for p in read('attempts/balanced8/five-ground1/copper.circuit.json'):
    if p['type']=='pcb_via':expected.append(('via',*world(p),p['outer_diameter'],p['hole_diameter']))
  else:
   parts=read('out/autorouter/placement.json') if name=='codex-tsc-2' else data.get('components',data.get('prefix'))
   pos={p.get('componentId',p.get('ref')):world(p['center']) for p in parts}
  seen=set()
  for t in data['traces']:
   prev=None
   for p in t['route']:
    if p['route_type']=='via':
     key=tuple(round(v,6) for v in world(p))
     if not name.startswith('fable') and (not name.startswith('codex') or key not in seen):
      expected.append(('via',*world(p),p.get('outer_diameter',p.get('via_diameter',t.get('viaDiameter',.3))),p.get('hole_diameter',p.get('via_hole_diameter',t.get('viaDrill',t.get('viaHoleDiameter',.15))))))
      seen.add(key)
     prev=dict(p,layer=p.get('to_layer')) if name=='codex-tsc-1' else None
    elif p['route_type']=='wire':
     if prev and p['layer']==prev['layer'] and math.dist(world(p),world(prev))>1e-7:
      l=data.get('physicalLayerMap',{}).get(p['layer'],p['layer']) if name=='codex-tsc-2' else p['layer']
      w=p['width']
      if name.startswith('fable'):w=min(w,prev['width'])
      if name=='codex-tsc-2':w=prev['width']
      expected.append(line(layers[l],world(prev),world(p),w))
     prev=p
    else: prev=None
 missing,extra=compare(expected,actual)
 distances={}
 for r,f in fps.items():
  p=pos[r]
  if isinstance(p,list):
   pts=pad_centers(f)
   distances[r]=max(min(math.dist(x,y) for y in p) for x in pts)
  else:distances[r]=math.dist(p,xy(f.GetPosition()))
 unmatched={r:d for r,d in distances.items() if d>.002}
 print(name,len(expected),len(actual),'missing',len(missing),missing[:1],'extra',len(extra),extra[:1],'position discrepancies',len(unmatched),list(unmatched.items())[:4],flush=True)
 return dict(source=src,source_sha256=hashlib.sha256((folder/src).read_bytes()).hexdigest(),segments=sum(t[0]!='via' for t in actual),vias=sum(t[0]=='via' for t in actual),unmatched_source=missing,unmatched_board=extra,movable_components=len(fps),max_position_delta_mm=max(distances.values()),position_discrepancies=unmatched)
checks={n:audit(n,p) for n,p in sources.items()}
(S/'tsc-geometry.json').write_text(json.dumps(checks,indent=2)+'\n')
