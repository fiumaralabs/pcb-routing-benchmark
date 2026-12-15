"""Render and inspect the SOM-C1 social cut. Run with scripts/race."""
import base64, concurrent.futures, hashlib, http.server, json, os, statistics, subprocess, sys, threading
from fractions import Fraction
from pathlib import Path
from playwright.sync_api import sync_playwright

OUT=Path('qa/race')
OUT.mkdir(exist_ok=True,parents=True)
FILE=Path('c1-x-race-1080x1350.mp4')
PREVIEWS=[0,1.97,2.25,2.5,3.8,5.6,7.8,10.6,12.5,14.7,17,20.8,23.7,25.45,26.8,29.5]
SHOTS=[0,2.5,3.8,5.6,6.6,8.2,10.6,12.5,14.7,17,20.8,23.7,25.2,25.95,26.8,29.5]
FF=['ffmpeg','-hide_banner','-loglevel','error','-y']
FPS=60
N=30*FPS

from final_data import source_data
class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args):pass

def grab(page,t):
    return base64.b64decode(page.evaluate("""t=>{
      render(t)
      const canvas=document.querySelector('canvas'), ctx=canvas.getContext('2d')
      for(const rect of [[0,0,1080,90],[0,1260,1080,90],[0,90,60,1170],[1020,90,60,1170]]){
        const pixels=new Uint32Array(ctx.getImageData(...rect).data.buffer)
        for(let i=0;i<pixels.length;i++){
          if(pixels[i]!==0xff17110d) throw new Error('Unsafe margin at '+t+' s in '+rect+' pixel '+i)
        }
      }
      return canvas.toDataURL().split(',')[1]
    }""",t))

def sheet(stills,dest,layout='4x4',w=350):
    subprocess.run(FF+['-i','concat:'+'|'.join(map(str,stills)),'-vf',
       f'scale={w}:-1:flags=lanczos,tile={layout}:padding=6:color=0x46525e','-q:v','1','-frames:v','1',str(dest)],check=True)

def capture(job):
    start,end=job
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.getenv('PW_CHROME'))
        page=browser.new_page()
        page.goto(url)
        assert page.evaluate('ready')==30 and page.evaluate('FPS')==60
        if mode=='preview':
            stills=[]
            for t in PREVIEWS if sys.argv[2]!='motion' else [2.1,2.2,2.3,2.4,25.15,25.5,25.75,26,26.35,27.15,27.55,27.9,28.15,28.35,28.5,28.7]:
                file=OUT/f'still-{t}.png'
                file.write_bytes(grab(page,t))
                stills.append(file)
            sheet(stills,OUT/f'iteration-{sys.argv[2]}.jpg')
        else:
            name=OUT/f'{start:04d}.mp4'
            cmd=FF+['-f','image2pipe','-framerate','60','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv',
                '-c:v','libx264','-preset','medium','-threads','4','-g','120','-crf','14','-maxrate','8500k',
                '-bufsize','10700k','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709',
                '-color_trc','bt709',str(name)]
            with subprocess.Popen(cmd,stdin=subprocess.PIPE) as encoder:
                for i in range(start,end):
                    encoder.stdin.write(grab(page,i/FPS))
                encoder.stdin.close()
                assert encoder.wait()==0
            print(name,name.stat().st_size,flush=True)
        browser.close()

def check_readouts():
    d=source_data(True)
    assert d==json.loads(Path('data-final.json').read_text())
    analysis=json.loads(Path('../scoring/analysis.json').read_text())
    rows=d['runs']
    assert len(d['models'])==5 and len(rows)==28 and d['tiles']==[r['key'] for r in rows]+[None,None]
    assert len({r['key'] for r in rows})==28
    assert {r['run'] for r in rows}=={1,2}
    assert d['judges']==['Codex','Claude'] and len(d['layers'])==6
    winner=rows[0]
    assert winner['key']==analysis['order'][0]=='astra-script-1'
    assert winner['rank']==1 and winner['ranks']=={'Codex':1,'Claude':1}
    assert (winner['vias'],round(winner['mm']),round(winner['minutes']))==(160,733,62)
    assert [m['display']['minutes'] for m in d['models'][:2]]==['58.6','139.8']
    assert d['models'][0]['rank']==2.75
    for m,rounded in zip(d['models'],[59,140]):
        sample=[r for r in rows if r['model']==m['key'] and r['tool']!='tscircuit']
        assert len(sample)==4 and round(statistics.mean(r['minutes'] for r in sample))==rounded
        assert m['minutes']==analysis['models_on_script_and_mcp'][m['key']]['means']['minutes']
    assert [(g['done'],g['n']) for g in d['tools']]==[(10,10),(10,10),(3,8)]
    assert sum(not r['done'] for r in rows if r['tool']=='tscircuit')==5
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.getenv('PW_CHROME'))
        page=browser.new_page()
        page.goto(url)
        assert page.evaluate('ready')==30
        frames=page.evaluate('Array.from({length:750},(_,i)=>audit((150+i)/60))')
        browser.close()
    assert frames[0]['models']==['GPT-6.3 Astra','Fable 5.2','GPT-6 Astra','Opus 5.5 max','Opus 5.5 med']
    assert frames[0]['tools']==['Scripts','MCP','tscircuit']
    limit=max(r['seconds'] for r in rows)
    assert limit==10820 and frames[600]['clock']=='2:40' and frames[-1]['clock']=='3:00'
    for i,frame in enumerate(frames):
        seconds=min(limit,16*i)
        assert frame['speed']==16*FPS and abs(frame['seconds']-seconds)<1e-8
        assert frame['clock']==f'{seconds//3600:.0f}:{int(seconds//60%60):02}'
        for j,r in enumerate(rows):
            assert abs(frame['progress'][j]-min(seconds/r['seconds'],1))<1e-8
        for passed,metric in [(True,'passed'),(False,'failed')]:
            assert frame[metric]==sum(r['seconds']<=seconds and r['done']==passed for r in rows)
    (OUT/'audit.json').write_text(json.dumps(dict(first=frames[0],milestone=frames[600],last=frames[-1],
        finishes={r['key']:150+(int(r['seconds'])+15)//16 for r in rows}),indent=2)+'\n')
    print('PASS: all source data, rankings, rounded means, clock and 28 finish times.',flush=True)

def verify():
    check_readouts()
    probe=['ffprobe','-v','error']
    info=json.loads(subprocess.check_output(probe+['-show_format','-show_streams','-of','json',FILE]))
    stream,=info['streams']
    assert (stream['width'],stream['height'])==(1080,1350)
    assert stream['codec_name']=='h264' and stream['pix_fmt']=='yuv420p'
    assert all(stream[k]=='bt709' for k in ('color_space','color_transfer','color_primaries'))
    assert stream['r_frame_rate']==stream['avg_frame_rate']=='60/1'
    assert int(stream['nb_frames'])==N and float(info['format']['duration'])==N/FPS
    raw=FILE.read_bytes()
    assert len(raw)<=40_000_000 and raw.index(b'moov')<raw.index(b'mdat')
    pts=sorted(map(int,subprocess.check_output(probe+['-show_entries','packet=pts','-of','csv=p=0',FILE]).splitlines()))
    assert len(pts)==N and all(p*Fraction(stream['time_base'])==Fraction(i,FPS) for i,p in enumerate(pts))
    decode=FF+['-xerror','-i',str(FILE)]
    # Compare every decoded frame, including the joins between independent batches.
    log=OUT/'diffs.txt'
    subprocess.run(decode+['-vf',f'tblend=all_mode=difference,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file={log}',
                           '-an','-f','null','-'],check=True)
    diff=[float(l.split('=')[-1]) for l in log.read_text().splitlines() if 'YAVG=' in l]
    assert len(diff)==N-1
    duplicates=[i+1 for i,v in enumerate(diff) if v==0]
    info['qa']=dict(sha256=hashlib.sha256(raw).hexdigest(),frames_decoded=len(diff)+1,exact_cadence=True,
                    faststart=True,adjacent_identical_luma=duplicates,max_luma_change=max(diff),
                    peak_frame=diff.index(max(diff))+1,contact_times=SHOTS)
    (OUT/'probe.json').write_text(json.dumps(info,indent=2)+'\n')
    print(FILE.resolve(),len(raw),'bytes',N/FPS,'seconds',len(duplicates),'unchanged frame pairs',max(diff),'peak mean luma change',flush=True)
    def select(times):
        return "select='"+'+'.join(f'eq(n,{round(t*FPS)})' for t in times)+"'"
    contact=Path('contact-race.png')
    poster=Path('poster-race.png')
    subprocess.run(decode+['-vf',select(SHOTS)+',scale=540:675:flags=lanczos,tile=4x4:padding=6:color=0x46525e',
                            '-frames:v','1',str(contact)],check=True)
    checks=[0,14.7,20.8,26.8]
    subprocess.run(decode+['-vf',select(checks),'-fps_mode','vfr',str(OUT/'final-%d.png')],check=True)
    poster.write_bytes((OUT/'final-1.png').read_bytes())
    for png in [poster,contact]:
        print(png.resolve(),png.stat().st_size,'bytes')
    print('PASS')

def main():
    global url,mode
    mode=sys.argv[1]
    assert mode in ('preview','render','verify','audit')
    source_data(True)
    http.server.ThreadingHTTPServer.request_queue_size=96
    with http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler) as server:
        threading.Thread(target=server.serve_forever,daemon=True).start()
        url=f'http://127.0.0.1:{server.server_port}/race.html'
        if mode in ('audit','render'):
            check_readouts()
        if mode=='audit':
            return
        if mode=='verify':
            verify()
            return
        if mode=='preview':
            capture((0,0))
            return
        edges=[0,150,300,450,630,900,1100,1400,1500,N]
        jobs=list(zip(edges,edges[1:]))
        with concurrent.futures.ThreadPoolExecutor(6) as pool:
            list(pool.map(capture,jobs))
        manifest=OUT/'parts.txt'
        manifest.write_text(''.join(f"file \'{a:04d}.mp4\'\n" for a,b in jobs))
        subprocess.run(FF+['-f','concat','-safe','0','-i',str(manifest),'-c','copy',
                        '-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1',
                        '-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',str(FILE)],check=True)
        print(FILE.resolve(),FILE.stat().st_size,flush=True)
        server.shutdown()

if __name__=='__main__':main()
