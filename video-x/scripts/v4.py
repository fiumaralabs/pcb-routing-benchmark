"""Render and inspect the SOM-C1 contest revision. Run with scripts/v4."""
import base64, concurrent.futures, hashlib, http.server, json, os, re, subprocess, sys, threading
from fractions import Fraction
from pathlib import Path
from playwright.sync_api import sync_playwright

OUT=Path('qa/contest-final')
OUT.mkdir(exist_ok=True,parents=True)
FILE=Path('c1-x-contest-final-1920x1080.mp4')
SHOTS=[1.8,5.5,10.5,11.8,14.4,16.9,21.4,26.8,31,33,35.6,38.3,41,45,49,53]
FF=['ffmpeg','-hide_banner','-loglevel','error','-y']
FPS=60
N=54*FPS

from final_data import source_data
class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args):pass

def grab(page,t):
    return base64.b64decode(page.evaluate("""t=>{
      render(t)
      return document.querySelector('canvas').toDataURL().split(',')[1]
    }""",t))

def sheet(stills,dest,layout='4x4',w=480):
    subprocess.run(FF+['-i','concat:'+'|'.join(map(str,stills)),'-vf',
       f'scale={w}:-1:flags=lanczos,tile={layout}:padding=6:color=0x46525e','-q:v','1','-frames:v','1',str(dest)],check=True)

def capture(job):
    start,end=job
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.getenv('PW_CHROME'))
        page=browser.new_page()
        page.goto(url)
        assert page.evaluate('ready')==54 and page.evaluate('FPS')==60
        if mode=='preview':
            stills=[]
            for t in SHOTS if sys.argv[2]!='motion' else [2.62,3.21,9.7,9.87,10,10.1,10.2,10.32,31.48,31.65,32,33.89,34.05,34.31,34.55,37.65]:
                file=OUT/f'still-{t}.png'
                file.write_bytes(grab(page,t))
                stills.append(file)
            sheet(stills,OUT/f'iteration-{sys.argv[2]}.jpg')
        else:
            name=OUT/f'{start:04d}.mp4'
            cmd=FF+['-f','image2pipe','-framerate','60','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv',
                '-c:v','libx264','-preset','medium','-threads','4','-g','120','-crf','14','-maxrate','9850k',
                '-bufsize','14500k','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709',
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
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.getenv('PW_CHROME'))
        page=browser.new_page()
        page.goto(url)
        assert page.evaluate('ready')==54
        frames=page.evaluate('Array.from({length:1141},(_,i)=>readouts((630+i)/60))')
        browser.close()
    final=frames[-1]
    assert len(final['tiles'])==30 and final['tiles'][-2:]==[None,None]
    assert final['means']==[m['display'] for m in d['models']]
    assert final['tools']==[[10,10],[10,10],[3,8]]
    for i,r in enumerate(d['runs']):
        tile=final['tiles'][i]
        assert tile['key']==r['key']
        assert tile['title']==r['tool']+' · run '+str(r['run'])
        expected=('done ' if r['done'] else 'failed ')+str(int(r['minutes']+.5))+' min'
        counts=['0 / 0'] if r['done'] else [str(r['errors'])+(' errors' if r['errors']!=1 else ' error')]
        if r['opens']:counts.append(str(r['opens'])+' open')
        assert tile['label']==expected and tile['counts']==counts
        for n,frame in enumerate(frames):
            item=frame['tiles'][i]
            fraction=min(1,n*10820/(1140*r['seconds']))
            assert abs(float(item['tokens'])-fraction*r['tokens']/1e6)<=.05000001
            assert item['counts']==(counts if fraction==1 else [])
            assert item['label']==(expected if fraction==1 else 'routing' if fraction>=.275 else 'placing')
    (OUT/'readouts.json').write_text(json.dumps(final,indent=2)+'\n')
    print('All tile counters, status changes, grid headers and reported means match.',flush=True)

def verify():
    check_readouts()
    probe=['ffprobe','-v','error']
    info=json.loads(subprocess.check_output(probe+['-show_format','-show_streams','-of','json',FILE]))
    stream,=info['streams']
    assert (stream['width'],stream['height'])==(1920,1080)
    assert stream['codec_name']=='h264' and stream['pix_fmt']=='yuv420p'
    assert all(stream[k]=='bt709' for k in ('color_space','color_transfer','color_primaries'))
    assert stream['r_frame_rate']==stream['avg_frame_rate']=='60/1'
    assert int(stream['nb_frames'])==N and float(info['format']['duration'])==N/FPS
    raw=FILE.read_bytes()
    assert len(raw)<=45_000_000 and raw.index(b'moov')<raw.index(b'mdat')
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
    contact=Path('contact-contest-final.png')
    poster=Path('poster-contest-final.png')
    subprocess.run(decode+['-vf',select(SHOTS)+',scale=768:-1:flags=lanczos,tile=4x4:padding=6:color=0x46525e',
                            '-frames:v','1',str(contact)],check=True)
    checks=[1.8,5.5,31,33,35.6,41,45,49,53]
    subprocess.run(decode+['-vf',select(checks),'-fps_mode','vfr',str(OUT/'final-%d.png')],check=True)
    poster.write_bytes((OUT/'final-3.png').read_bytes())
    for name,i in [('matrix',600),('routing',913),('layers',2062)]:
        subprocess.run(decode+['-vf',f"select='between(n,{i},{i+5})',scale=608:-1:flags=lanczos,tile=3x2:padding=4:color=0x425262",
                        '-frames:v','1',str(OUT/f'consecutive-{name}.png')],check=True)
    for png in [poster,contact]:
        print(png.resolve(),png.stat().st_size,'bytes')
    assert max(diff)<30
    assert not duplicates, duplicates[:30]
    print('PASS')

def main():
    global url,mode
    mode=sys.argv[1]
    assert mode in ('preview','render','verify','audit')
    source_data(mode=="verify")
    http.server.ThreadingHTTPServer.request_queue_size=96
    with http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler) as server:
        threading.Thread(target=server.serve_forever,daemon=True).start()
        url=f'http://127.0.0.1:{server.server_port}/contest-v4.html'
        if mode=='audit':
            check_readouts()
            return
        if mode=='verify':
            verify()
            return
        if mode=='preview':
            capture((0,0))
            return
        edges=[0,570,810,1050,1392,1878,2328,2772,N]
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
