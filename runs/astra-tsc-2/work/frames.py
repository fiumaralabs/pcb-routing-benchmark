from export import *
from concurrent.futures import ThreadPoolExecutor
import os,subprocess,time
root=Path('frames')
start=1797247415
def drawings(job):
    idx,pcb,rec=job
    svgfile=root/('%04d.svg'%idx)
    if type(pcb) is str:
        src=Path('tmp')/('frame%04d.kicad_pcb'%idx)
        src.write_text(pcb)
    else:src=pcb
    subprocess.run(['./svg',str(svgfile),str(src)],check=True)
    assert svgfile.stat().st_size>10000 and 'width="32.9946mm"' in svgfile.read_text()[:1000]
    if type(pcb) is str:src.unlink()
    return dict(frame=idx,t=round(time.time()-start,3),**rec)
def save(jobs,first=False,workers=4):
    path=root/'log.jsonl'
    last=0
    if not first:last=json.loads(path.read_text().splitlines()[-1])['t']
    with path.open('w' if first else 'a') as log:
        with ThreadPoolExecutor(max_workers=workers) as pool:
            for rec in pool.map(drawings,jobs):
                rec['t']=round(max(rec['t'],last+.01),3)
                last=rec['t']
                log.write(json.dumps(rec)+'\n')
                log.flush()
                if rec['frame']%20==0:print('saved',rec['frame'],flush=True)
def place():
    data=read('solution.json')
    a,b,c,d,e=records(data)
    group={'U5':data['o']['host'] and 'host','Y2':'host','L1':'buck','U1':'buck','L4':'RF','L5':'RF','L6':'RF','U10':'GNSS','J10':'GNSS'}
    seq=[x['componentId'] for x in data['prefix']]
    frames=[]
    for i,ref in enumerate(seq):
        if i+1<len(seq) and group.get(seq[i+1]) and group.get(ref)==group.get(seq[i+1]):continue
        placed=i+1
        rec=dict(phase='place',step=group.get(ref) or ref,placed=placed,vias=0,unrouted=315,reconstructed=True)
        frames.append((len(frames)+1,a+''.join(b[:placed])+e,rec))
    save(frames,True)

def run_counts(group):
    i,batch=group
    path=Path(f'tmp/counts{i}.json')
    path.write_text(json.dumps(batch))
    return json.loads(subprocess.check_output(['./kp','countframe.py',str(path)],text=True))
def pour_check(job):
    idx,path,r=job
    proj=path.with_suffix('.kicad_pro')
    proj.write_bytes(Path('out/c1.kicad_pro').read_bytes())
    fn=path.with_suffix('.json')
    with open('logs/pourframe.log','a') as log:
        subprocess.run(['kicad-cli','pcb','drc','--refill-zones','--save-board','--severity-all','--format','json','-o',str(fn),str(path)],stdout=log,stderr=log,check=True)
    r['unrouted']=len(read(fn)['unconnected_items'])
def route():
    data=read('solution.json')
    a,b,c,z,e=records(data)
    initial=a+''.join(b)
    jobs=[]
    start_id=len((root/'log.jsonl').read_text().splitlines())+1
    assert start_id==74
    total=0
    tracks=''
    for i,rec in enumerate(c):
        tracks+=rec
        total+=rec.count('(via ')
        t=data['traces'][i]
        stitch='stitch' in t
        r=dict(phase='pour' if stitch else 'route',step=t['connection_name']+' '+t['link'],placed=78,vias=total,unrouted=None,reconstructed=True)
        idx=start_id+i
        path=Path(f'tmp/step{idx}.kicad_pcb')
        path.write_text(initial+tracks+e)
        jobs.append((idx,path,r))
    paths=[str(j[1]) for j in jobs]
    count=4
    with ThreadPoolExecutor(max_workers=count) as pool:
        result=pool.map(run_counts,[(i,paths[i::count]) for i in range(count)])
        ns={k:v for m in result for k,v in m.items()}
    for _,path,r in jobs:
        r['unrouted']=ns[str(path)]
    print('counts',len(jobs),jobs[0][2],jobs[-1][2],flush=True)
    zones=[]
    for i,region in enumerate(data['regions']):
        r=dict(phase='pour',step=region['connectivityKey']+' '+layers[region['layer']],placed=78,vias=total,unrouted=None,reconstructed=True)
        idx=start_id+len(jobs)+len(zones)
        path=Path(f'tmp/step{idx}.kicad_pcb')
        if i+1==len(z):
            path=Path('out/c1.kicad_pcb')
            r['unrouted']=len(read('drc.json')['unconnected_items'])
        else:path.write_text(initial+tracks+''.join(z[:i+1])+e)
        zones.append((idx,path,r))
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(pour_check,zones[:-1]))
    print('zones',[j[2]['unrouted'] for j in zones],flush=True)
    all_jobs=jobs+zones
    save(all_jobs)
    for _,path,r in all_jobs[:-1]:
        assert path.parent==Path('tmp')
        path.unlink()
        for ext in ['.kicad_pro','.json','.kicad_prl']:
            path.with_suffix(ext).unlink(missing_ok=True)
if __name__=='__main__':
    if sys.argv[1] in ('place','all'):place()
    if sys.argv[1] in ('route','all'):route()
