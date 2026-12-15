"""Recompute the winning solve in tmp/replay, and compare geometry with the submission."""
import json,shutil,subprocess,sys,os,time,pathlib,hashlib
from pathlib import Path
assert Path('hardware/c1/c1.kicad_pcb').exists()
base=Path('tmp/replay')
base.mkdir(parents=True,exist_ok=True)
os.environ['TMPDIR']=str(Path('tmp').resolve())
os.environ['PYTHONDONTWRITEBYTECODE']='1'
def read(p):return json.loads(Path(p).read_text())
cfg=read('code/settings.json')
def opt(k):return json.dumps(k,separators=(',',':'))
start=time.monotonic()
logs=open('logs/replay.log','w')
def run(*a):subprocess.run(list(a),check=True,stdout=logs,stderr=logs)
def stage(s):
    print(round(time.monotonic()-start,1),s,flush=True)
def route(script,src,dest,*args):
    stage(script+' → '+dest)
    if script=='recover':
        run('bun','code/recover.ts',src,args[0],base/dest,args[1])
    else:
        run('bun',f'code/{script}.ts',src,base/dest,*args)
    result=base/(dest+'.json')
    b=read(result)
    print('  ',len(b['traces']),'jobs',b['stats']['vias'],'vias',b['stats']['length'],'mm',flush=True)
    return result
def drc(src):
    board=base/'c1.kicad_pcb'
    run('./kp','code/convert.py',src,board)
    run('kicad-cli','pcb','drc','--format','json','--all-track-errors','--refill-zones','--save-board','-o',base/'inspect.json',board)
    groups=base/(src.stem+'-groups.json')
    run('./kp','code/islands.py',groups,board)
    return groups
shutil.copyfile('hardware/c1/c1.kicad_pro',base/'c1.kicad_pro')
stage('pack')
run('bun','code/repack.ts',base/'packed.json')
prior=route('sequence',base/'packed.json','first',opt(cfg['routing']))
for i,rc in enumerate(cfg['recover']):
    groups=drc(prior)
    prior=route('recover',prior,'recover'+str(i),groups,opt(rc))
for i,rc in enumerate(cfg['retry']):
    prior=route('retry',prior,'retry'+str(i),opt(rc))
for mod,k in [('regulator','regulator'),('refine','tune'),('planes','planes')]:
    prior=route(mod,prior,mod,opt(cfg[k]))
prior=route('bus',prior,'bus')
prior=route('fence',prior,'fence',opt(cfg['stitches']))
(base/'returns-input.json').write_text(opt(cfg['returns']))
prior=route('returns',prior,'returns',base/'returns-input.json')
prior=route('legend',prior,'legend',opt(cfg['legend']))
groups=drc(prior)
stage('compare')
new=read(prior)
goal=read('tscircuit.json')
def geometry(b):
    tracks=[(t['connection_name'],t['route'],t['viaDiameter'],t['viaHoleDiameter']) for t in b['traces']]
    return {'footprints':b['components'],'routing':tracks,'zones':b['regions'],'board':b['board'],'label_fields':b['labels'],'silk':b['silk']}
a,g=geometry(new),geometry(goal)
changed=[k for k in g if g[k]!=a[k]]
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
info=dict(geometry_equal=a==g,changed=changed,submitted_sha256=digest(g),replayed_sha256=digest(a),
          unconnected=len(read(base/'inspect.json')['unconnected_items']),elapsed_seconds=round(time.monotonic()-start,2))
(base/'comparison.json').write_text(json.dumps(info,indent=2)+'\n')
print(info,flush=True)
assert a==g and info['unconnected']==0
