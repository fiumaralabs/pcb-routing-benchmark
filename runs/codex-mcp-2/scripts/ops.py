import json,urllib.request,subprocess,pathlib,time,datetime
ROOT=pathlib.Path(__file__).resolve().parents[1]
BOARD=ROOT/'out/c1.kicad_pcb'
def call(name,arguments):
 q={'name':name,'arguments':arguments};req=urllib.request.Request('http://127.0.0.1:32122',data=json.dumps(q).encode(),headers={'Content-Type':'application/json'})
 try:
  with urllib.request.urlopen(req,timeout=7200) as r: res=json.load(r)
 except urllib.error.HTTPError as e:raise RuntimeError(e.read().decode())
 txt='\n'.join(c.get('text','') for c in res.get('content',[]))
 try: v=json.loads(txt)
 except: v={'text':txt}
 if res.get('isError') or v.get('success') is False:raise RuntimeError(txt)
 return v

def frame(phase,step,placed=None,reconstructed=False):
 log=ROOT/'frames/log.jsonl';n=len(log.read_text().splitlines())+1 if log.exists() else 1
 f=ROOT/'frames'/f'{n:04}.svg'
 with (ROOT/'logs/export.log').open('a') as out:
  subprocess.run(['kicad-cli','pcb','export','svg','--layers','F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Silkscreen,Edge.Cuts,F.Fab','--mode-single','--fit-page-to-board','--exclude-drawing-sheet','-o',str(f),str(BOARD)],stdout=out,stderr=out,check=True)
 s=BOARD.read_text();row={'frame':f.name,'t':datetime.datetime.now(datetime.timezone.utc).isoformat(),'phase':phase,'step':step,'placed':placed,'vias':s.count('(via\n'),'unrouted':None}
 with (ROOT/'logs/counts.log').open('a') as err:
  counts=json.loads(subprocess.check_output(['/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3',str(ROOT/'scripts/counts.py'),str(BOARD)],stderr=err))
 row.update(counts)
 if reconstructed:row['reconstructed']=True
 with log.open('a') as out:out.write(json.dumps(row)+'\n')
 return n
if __name__=='__main__':
 import sys
 if sys.argv[1]=='frame': print(frame(sys.argv[2],sys.argv[3]))
 else: print(json.dumps(call(sys.argv[1],json.loads(sys.argv[2]) if len(sys.argv)>2 else {})))
