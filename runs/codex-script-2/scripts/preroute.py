import pcbnew as p,json,subprocess,time
from pathlib import Path
b=p.LoadBoard('out/c1.kicad_pcb');fs={f.GetReference():f for f in b.GetFootprints()}
def v(x,y):return p.VECTOR2I(p.FromMM(x),p.FromMM(y))
def xy(q):return [p.ToMM(q.x),p.ToMM(q.y)]
def pad(r,n):return next(z for z in fs[r].Pads() if z.GetNumber()==n)
def track(net,pts,width=.199,layer=p.F_Cu,locked=True):
 for a,c in zip(pts,pts[1:]):
  if a==c:continue
  t=p.PCB_TRACK(b);t.SetStart(v(*a));t.SetEnd(v(*c));t.SetWidth(p.FromMM(width));t.SetLayer(layer);t.SetNetCode(net);t.SetLocked(locked);b.Add(t)
def conn(r,n,s,m,pts=[],w=.199):
 a=pad(r,n);c=pad(s,m);assert a.GetNetCode()==c.GetNetCode();track(a.GetNetCode(),[xy(a.GetPosition())]+pts+[xy(c.GetPosition())],w)
frame=max(int(q.stem) for q in Path('frames').glob('[0-9][0-9][0-9][0-9].svg'))
def save(step,phase='route'):
 global frame
 frame+=1;b.BuildConnectivity();p.SaveBoard('out/c1.kicad_pcb',b);p.SaveBoard(f'checkpoints/{frame:04}-{phase}.kicad_pcb',b)
 subprocess.run(['kicad-cli','pcb','export','svg','--layers','F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Silkscreen,Edge.Cuts,F.Fab','--mode-single','--fit-page-to-board','--exclude-drawing-sheet','-o',f'frames/{frame:04}.svg','out/c1.kicad_pcb'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 with open('frames/log.jsonl','a') as z:z.write(json.dumps({'frame':frame,'t':time.time(),'phase':phase,'step':step,'placed':78,'vias':sum(isinstance(t,p.PCB_VIA) for t in b.GetTracks()),'unrouted':b.GetConnectivity().GetUnconnectedCount(False)})+'\n')
conn('J1','1','U3','35',[[4.6,2.5],[7.4,5.3]]);save('LTE 50 ohm top-layer feed')
conn('U10','B9','J10','1',[[29.9,6.975]]);save('GNSS 50 ohm top-layer feed')
conn('U5','31','L4','1');save('Host RF launch')
conn('L4','2','L5','1');conn('L4','2','C40','1',[[26.8,18.9]]);save('RF match 1')
conn('L5','2','L6','1');conn('L5','2','C41','1',[[26.8,17.3]]);save('RF match 2')
conn('L6','2','J2','1');conn('L6','2','C42','1',[[26.8,15.9]]);save('BLE UFL feed')
# Low-inductance regulator switch node.
conn('U1','5','L1','1',[[7.95,26.3]],.35);save('Buck switch loop')
# Ground vias in exposed pads require filled and capped fabrication.
gnd=b.FindNet('GND').GetNetCode()
def via(x,y,net=gnd,d=.3,drill=.15):
 t=p.PCB_VIA(b);t.SetPosition(v(x,y));t.SetWidth(p.FromMM(d));t.SetDrill(p.FromMM(drill));t.SetViaType(p.VIATYPE_THROUGH);t.SetLayerPair(p.F_Cu,p.B_Cu);t.SetNetCode(net);b.Add(t)
for r,nums in [('U3',['45','47','49','51','53','68','70','72','54','55','56','73','75','77','80','81','83','85','87','89','90','91','92','93','94']),('U5',['49']),('U8',['9']),('U10',['C3','E3','F4','G5','B2','B8','H8'])]:
 for n in nums:
  x,y=xy(pad(r,n).GetPosition());via(x,y)
 save(r+' thermal and ground reference vias')
for r in ['J1','J2','J10','C40','C41','C42','C35','C36','C37','C39','C1','C8','C9','C2','C3','C4','C5','C6','C7','C22','C30','C31','C32','C33','C34','C43','C80','C81']:
 for z in fs[r].Pads():
  if z.GetNumber() and z.GetNetname()=='GND':via(*xy(z.GetPosition()))
 save(r+' ground return')
# Continuous In1 reference, plus bottom ground sheet. Top ground will be filled after routing.
for layer in [p.In1_Cu,p.B_Cu]:
 z=p.ZONE(b);z.SetLayer(layer);z.SetNetCode(gnd);z.SetLocalClearance(p.FromMM(.15));z.SetPadConnection(p.ZONE_CONNECTION_FULL);z.SetMinThickness(p.FromMM(.1));z.SetThermalReliefGap(p.FromMM(.15));z.SetThermalReliefSpokeWidth(p.FromMM(.15));o=z.Outline();o.NewOutline()
 for x,y in [(0,0),(33,0),(33,31),(0,31)]:o.Append(p.FromMM(x),p.FromMM(y))
 b.Add(z)
p.ZONE_FILLER(b).Fill(b.Zones());save('In1 and bottom GND reference planes','pour')
p.ExportSpecctraDSN(b,'out/c1.dsn')
print('DONE')
