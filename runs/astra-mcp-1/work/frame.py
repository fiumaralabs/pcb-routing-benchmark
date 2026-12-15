import os,time,sys,subprocess,json
from pathlib import Path
path=Path('frames/log.jsonl')
num=len(path.read_text().splitlines())+1 if path.exists() else 1
board="out/c1.kicad_pcb"
phase,step,placed=sys.argv[1:4]
def launch(args):
 with open("logs/frames.log","a") as out:
  subprocess.run(["kicad-cli","pcb",*args,board],stdout=out,stderr=out,check=True)
launch(["export","svg","--layers","F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Silkscreen,Edge.Cuts,F.Fab","--mode-single","--fit-page-to-board","--exclude-drawing-sheet","-o",f"frames/{num:04}.svg"])
with open("logs/measure.log","a") as err: opens,holes=map(int,subprocess.check_output(["./count.py"],stderr=err).split())
info=dict(frame=num,t=round(time.time()-float(Path("logs/start").read_text()),2),phase=phase,step=step,placed=int(placed),vias=holes,unrouted=opens)
with path.open("a") as out: print(json.dumps(info),file=out)
print(json.dumps(info))
