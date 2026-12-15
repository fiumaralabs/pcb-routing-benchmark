"""Orchestrate independent ranges of deterministic frames and remux the H.264 chunks."""
import subprocess, concurrent.futures, pathlib, sys
cuts={'contest':('c1-x-contest-1920x1080.mp4',[0,360,720,1050,1380,1680,1980]),
      'hero':('c1-x-astra-build-1080x1080.mp4',[0,480,960,1440])}
def capture(job):
 cut,a,b=job
 name=f'{a:04d}-{b:04d}.mp4'
 with open(f'qa/{cut}/{name}.log','w') as log:
  subprocess.run(['scripts/run',cut,'--range',str(a),str(b),'--out',name],check=True,stdout=log,stderr=log)
 print('Encoded',cut,a,b,flush=True)
if __name__=='__main__':
 jobs=[]
 for cut in sys.argv[1:] or cuts:
  path=pathlib.Path('qa')/cut
  path.mkdir(exist_ok=True,parents=True)
  output,frames=cuts[cut]
  with open(path/'parts.txt','w') as f:
   for a,b in zip(frames,frames[1:]):
    jobs.append((cut,a,b));f.write(f"file '{a:04d}-{b:04d}.mp4'\n")
 with concurrent.futures.ThreadPoolExecutor(6) as pool:list(pool.map(capture,jobs))
 for cut in sys.argv[1:] or cuts:
  out=cuts[cut][0]
  subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'qa/{cut}/parts.txt','-c','copy','-movflags','+faststart',out],check=True)
  print(out,pathlib.Path(out).stat().st_size)
