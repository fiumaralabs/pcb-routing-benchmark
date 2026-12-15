import pcbnew as p, json, time, subprocess, pathlib, os
ROOT=pathlib.Path(__file__).resolve().parents[1]
START=1796985332
CLI='/opt/homebrew/bin/kicad-cli'
def v(x,y): return p.VECTOR2I(p.FromMM(x),p.FromMM(y))
def xy(a): return (p.ToMM(a.x),p.ToMM(a.y))
def save(b,path='out/c1.kicad_pcb'): p.SaveBoard(str(ROOT/path),b)
def frame(b,phase,step,placed=78,reconstructed=False):
 save(b)
 log=ROOT/'frames/log.jsonl'
 n=sum(1 for _ in log.open()) if log.exists() else 0
 b.BuildConnectivity()
 data={'frame':n,'t':time.time()-START,'phase':phase,'step':step,'placed':placed,'vias':sum(isinstance(t,p.PCB_VIA) for t in b.GetTracks()),'unrouted':b.GetConnectivity().GetUnconnectedCount(False)}
 if reconstructed:data['reconstructed']=True
 with log.open('a') as f:f.write(json.dumps(data)+'\n')
 with (ROOT/'logs/export.log').open('a') as f:
  subprocess.run([CLI,'pcb','export','svg','--layers','F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Silkscreen,Edge.Cuts,F.Fab','--mode-single','--fit-page-to-board','--exclude-drawing-sheet','-o',str(ROOT/f'frames/{n:04}.svg'),str(ROOT/'out/c1.kicad_pcb')],stdout=f,stderr=f,check=True)
def track(b,net,points,width=.127,layer=p.F_Cu):
 if isinstance(net,str):net=b.FindNet(net).GetNetCode()
 for a,c in zip(points,points[1:]):
  if a==c:continue
  t=p.PCB_TRACK(b);t.SetStart(v(*a));t.SetEnd(v(*c));t.SetWidth(p.FromMM(width));t.SetLayer(layer);t.SetNetCode(net);b.Add(t)
def via(b,net,point,size=.3,drill=.15):
 if isinstance(net,str):net=b.FindNet(net).GetNetCode()
 t=p.PCB_VIA(b);t.SetPosition(v(*point));t.SetWidth(p.FromMM(size));t.SetDrill(p.FromMM(drill));t.SetViaType(p.VIATYPE_THROUGH);t.SetLayerPair(p.F_Cu,p.B_Cu);t.SetNetCode(net);b.Add(t);return t
