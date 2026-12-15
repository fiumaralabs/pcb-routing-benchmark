"""Decode the complete deliverables, check cadence, data and container, and extract inspection frames."""
import json,sys,subprocess,hashlib,math
from pathlib import Path
from statistics import mean
from fractions import Fraction
from encode import cuts

def verify_data():
    d=json.loads(Path('data.json').read_text())
    obj=json.loads(Path('../scoring/objective.json').read_text())['contestants']
    judges=[json.loads(Path('../scoring/judge-'+j+'.json').read_text()) for j in ('claude','codex')]
    assert len(d['runs'])==len(obj)==12 and len(d['models'])==3
    for i,r in enumerate(d['runs']):
        k=r['key']
        a=obj[k]
        g=json.loads(Path(f'geometry/{k}.json').read_text())
        assert len(g['footprints'])==d['parts']==78
        assert d['castellations']==sum(p['drill_mm'][0]>0 for p in a['j20']['submitted_pads'])==56
        assert d['board']==a['board']
        assert r['score']==mean(j['boards'][a['id']]['scores']['overall']['score'] for j in judges)
        assert r['errors']==a['drc_baseline']['errors']==0 and r['unrouted']==a['drc_baseline']['unconnected']==0
        assert r['minutes']==a['wall_clock_seconds']/60
        assert len(g['vias'])==r['vias']==a['routing']['via_count']
        assert len(g['tracks'])==a['routing']['segments']
        assert math.isclose(sum(t['length'] for t in g['tracks']),r['mm'],abs_tol=.001)
        assert r['mm']==a['routing']['track_length_mm']
        assert math.isclose(r['rf'],sum(t['length'] for t in g['tracks'] if t['net'] in g['antenna']),abs_tol=.001)
        assert r['rfVias']==sum(v['net'] in g['antenna'] for v in g['vias'])==0
    assert max(d['runs'],key=lambda r:r['score'])['key']==d['winner']=='astra-script-1'
    for i,m in enumerate(d['models']):
        for k in ['score','vias','mm']:assert m[k]==mean(r[k] for r in d['runs'][4*i:4*i+4])
    print("All 12 boards, judge scores, model averages and winner match.")
def check(cut):
    file,edges=cuts[cut]
    n=edges[-1]
    result=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_format','-show_streams','-of','json',file]))
    s,=result['streams']
    assert s['codec_name']=='h264' and s['pix_fmt']=='yuv420p'
    assert s['width']==(1920 if cut=='contest' else 1080) and s['height']==1080
    assert s['avg_frame_rate']==s['r_frame_rate']=='60/1' and int(s['nb_frames'])==n
    assert float(result['format']['duration'])==n/60
    raw=Path(file).read_bytes()
    assert raw.index(b'moov')<raw.index(b'mdat')
    assert len(raw)<40000000
    pts=sorted(int(t) for t in subprocess.check_output(['ffprobe','-v','error','-show_entries','packet=pts','-of','csv=p=0',file]).splitlines())
    assert len(pts)==n and all(pts[i]*Fraction(s['time_base'])==Fraction(i,60) for i in range(n))
    ff=['ffmpeg','-y','-loglevel','error','-xerror','-i',file]
    hashes=[l.split(',')[-1].strip() for l in subprocess.check_output(ff+['-f','framemd5','-']).decode().splitlines() if not l.startswith('#')]
    assert len(hashes)==n
    repeats=[i for i in range(1,n) if hashes[i]==hashes[i-1]]
    result['qa']=dict(sha256=hashlib.sha256(raw).hexdigest(),frames_decoded=len(hashes),exact_cadence=True,faststart=True,adjacent_duplicates=repeats)
    Path('qa/'+cut+'-probe.json').write_text(json.dumps(result,indent=2)+'\n')
    print(file,len(raw),n,n/60,'seconds, adjacent repeats',repeats[:30],flush=True)
    if cut=='contest':
        shots=[.55,2.4,3.8,5.9,8.5,12,16,19.9,21.32,23.3,25.39,31]
        checks=[.55,12,23.3,31];poster=.55;size=608
    else:
        shots=[.6,2.42,3.6,5.25,7.95,9.3,12,15.57,17.33,18.27,19.5,22]
        checks=[.6,3.6,12,22];poster=22;size=400
    def select(times):
        return "select='"+'+'.join('eq(n,'+str(round(t*60))+')' for t in times)+"'"
    subprocess.run(ff+['-vf',select(shots)+f',scale={size}:-1:flags=lanczos,tile=3x4:padding=5:color=0x433456','-frames:v','1',f'contact-{cut}.png'],check=True)
    subprocess.run(ff+['-vf',select(checks),'-fps_mode','vfr',f'qa/{cut}-final-%d.png'],check=True)
    Path(f'poster-{cut}.png').write_bytes(Path(f'qa/{cut}-final-{checks.index(poster)+1}.png').read_bytes())
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f'qa/{cut}-final-%d.png','-vf',f'scale={size+120}:-1:flags=lanczos,tile=2x2:padding=4:color=0x554575','-frames:v','1',f'qa/{cut}-four.png'],check=True)
    assert not repeats
if __name__=='__main__':
    verify_data()
    for cut in sys.argv[1:] or cuts:check(cut)
