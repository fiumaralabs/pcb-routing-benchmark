"""Check the recording against the saved solver output and actual KiCad plot."""
from collections import Counter
import json,re,subprocess
from pathlib import Path
from xml.etree import ElementTree as ET
p=Path('frames')
rows=[json.loads(x) for x in (p/'log.jsonl').read_text().splitlines()]
pcb=json.loads(Path('tscircuit.json').read_text())
nb,nj,nz=map(len,(pcb['components'],pcb['traces'],pcb['regions']))
assert len(rows)==len(list(p.glob('*.svg')))==nb+nj+nz
t=-1
via=0
last=None
for i,r in enumerate(rows,1):
    fn=f'{i:04d}.svg'
    assert r['frame']==i and r['file']==fn and r['t']>=t
    t=r['t']
    assert r['reconstructed'] and r['placed']==min(i,nb) and r['unrouted']>=0
    if i<=nb:
        phase='place'
        j=i
    elif i<=nb+nj:
        phase='route'
        j=i-nb
        via+=sum(x['route_type']=='via' for x in pcb['traces'][j-1]['route'])
    else:
        phase='pour'
        j=i-nb-nj
    assert (r['phase'],r['step'],r['vias'])==(phase,j,via)
    root=ET.parse(p/fn).getroot()
    assert root.attrib['viewBox'].endswith('32.9946 30.9880') and root.find('.//{*}path') is not None
    h=(p/fn).read_text().split('</title>',1)[1]
    assert last!=h
    last=h
assert rows[nb-1]['unrouted']==315 and rows[-1]['unrouted']==0 and via==pcb['stats']['vias']
subprocess.run(['code/plot','out/c1.kicad_pcb','tmp/frame-check.svg'],check=True)
assert Path('tmp/frame-check.svg').read_text().split('</title>',1)[1]==last
out={'total':len(rows),'phases':dict(Counter(r['phase'] for r in rows)),'reconstructed':True,'baseline_after_placement':rows[nb-1]['unrouted'],'open_after_each_pour':[r['unrouted'] for r in rows[-nz:]],'final_plot_matches_board':True,'timestamps':'elapsed seconds since contest run start at SVG export'}
Path('recording-check.json').write_text(json.dumps(out,indent=2)+'\n')
print(out)
