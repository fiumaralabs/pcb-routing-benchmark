import pcbnew as p,json,math,subprocess,time,os
from pathlib import Path
b=p.LoadBoard('hardware/c1/c1.kicad_pcb'); fs={f.GetReference():f for f in b.GetFootprints()}
def v(x,y):return p.VECTOR2I(p.FromMM(x),p.FromMM(y))
def xy(q):return [p.ToMM(q.x),p.ToMM(q.y)]
def pos(r,x,y,a=0):
 f=fs[r];f.SetOrientationDegrees(a);f.SetPosition(v(x,y));f.Reference().SetVisible(False);f.Value().SetVisible(False)
def bbox(f):
 q=f.GetBoundingBox(False,False);return [p.ToMM(z) for z in [q.GetLeft(),q.GetTop(),q.GetRight(),q.GetBottom()]]
fixed={
'J20':(16.5,15.5,0),'U3':(14,12.8,0),'J1':(2.5,2.5,90),
'U5':(27,24.1,90),'U8':(16.6,26,0),'U10':(28.4,4.2,270),'J10':(29.2,9.2,180),
'J2':(26.8,13.1,0),'L4':(26.8,19.7,90),'L5':(26.8,18.1,90),'L6':(26.8,16.5,90),
'C40':(28,18.9,0),'C41':(28,17.3,0),'C42':(28,15.9,0),
'Y1':(24.8,18.2,90),'Y2':(27.8,29.3,0), 'C35':(22.8,22.3,90),'C36':(22.8,23.8,90),'C37':(25.4,20,0),
'L3':(21.6,23.5,90),'L1':(9.8,26.6,0),'U1':(6.3,26.3,0),
'C2':(2.8,13.8,90),'C3':(2.8,18.6,90),
}
placed=[]; boxes={}
# Board origin at top left.
for a,c in [((0,0),(33,0)),((33,0),(33,31)),((33,31),(0,31)),((0,31),(0,0))]:
 s=p.PCB_SHAPE();s.SetShape(p.SHAPE_T_SEGMENT);s.SetStart(v(*a));s.SetEnd(v(*c));s.SetLayer(p.Edge_Cuts);s.SetWidth(p.FromMM(.05));b.Add(s)
# save actual placement stages
start=time.time(); frame=len(list(Path('frames').glob('[0-9][0-9][0-9][0-9].svg')))
def save(step):
 global frame
 frame+=1;b.BuildConnectivity();path=f'checkpoints/place-{frame:03}.kicad_pcb';p.SaveBoard(path,b)
 # Render only the placed objects for a stable board-sized frame.
 t=p.LoadBoard(path)
 for f in list(t.GetFootprints()):
  if f.GetReference() not in placed:t.Delete(f)
 p.SaveBoard('frames/current.kicad_pcb',t)
 subprocess.run(['kicad-cli','pcb','export','svg','--layers','F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Silkscreen,Edge.Cuts,F.Fab','--mode-single','--fit-page-to-board','--exclude-drawing-sheet','-o',f'frames/{frame:04}.svg','frames/current.kicad_pcb'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 with open('frames/log.jsonl','a') as z:z.write(json.dumps({'frame':frame,'t':time.time(),'phase':'place','step':step,'placed':len(placed),'vias':0,'unrouted':b.GetConnectivity().GetUnconnectedCount(False)})+'\n')
for r,loc in fixed.items():
 pos(r,*loc);placed.append(r)
 if r!='J20':boxes[r]=bbox(fs[r])
 save(r)
# Collision and castellation keep-in constraints. Corners are allowed near board edge.
def valid(bb):
 x1,y1,x2,y2=bb
 if x1<.25 or y1<.25 or x2>32.75 or y2>30.75:return False
 if y2>6.745 and y1<24.255 and (x1<1.5 or x2>31.5):return False
 if y1<1.5 and x2>7.745 and x1<25.255:return False
 if y2>29.5 and x2>5.745 and x1<23.255:return False
 return all(x2+.06<=a or x1-.06>=c or y2+.06<=d or y1-.06>=e for a,d,c,e in boxes.values())
# Target pad for each supply/critical component. Other two-terminal parts use connected IC pins.
targets={
'C1':('U1','2'),'C8':('U1','4'),'C9':('L1','2'),
'C4':('U3','42'),'C5':('U3','42'),'C6':('U3','43'),'C7':('U3','43'),
'C22':('U3','24'),'C26':('U3','14'),
'C30':('U5','48'),'C31':('U5','10'),'C32':('U5','22'),'C33':('U5','36'),'C34':('U5','47'),
'C35':('U5','45'),'C36':('U5','43'),'C37':('U5','33'),'C39':('U5','33'),
'C43':('U8','8'),'C80':('U10','B1'),'C81':('U10','J4'),
'FB2':('U5','45'),'R33':('U5','30'),'C44':('U5','30'),'C45':('R33','1'),
'R34':('R33','1'),'Q1':('U3','15'),
'R24':('U3','62'),'R25':('U3','63'),'R26':('U3','64'),
'R21':('U3','13'),'R22':('U3','12'),'R23':('U3','11'),
'R68':('U3','17'),'R69':('U3','18'),'R70':('U3','23'),'R71':('U3','22'),
'R72':('U3','25'),'R73':('U3','16'),'R74':('U3','38'),'R75':('U3','39'),
}
def pad(r,n):return next(pad for pad in fs[r].Pads() if pad.GetNumber()==n)
# Largest first among support parts, then dedicated decouplers ahead of generic resistors.
remaining=[r for r in fs if r not in placed]
remaining.sort(key=lambda r: (0 if r in ['C8','C9','C30','C22'] else 1 if r.startswith('C') and r in targets else 2,-(bbox(fs[r])[2]-bbox(fs[r])[0])*(bbox(fs[r])[3]-bbox(fs[r])[1])))
for r in remaining:
 f=fs[r]; candidates=[]
 specific=targets.get(r)
 if specific and specific[0] in placed: target=xy(pad(*specific).GetPosition())
 else:
  nets={q.GetNetname() for q in f.Pads() if q.GetNetname() and q.GetNetname() not in ['GND','VIN','VDD_HOST_1V8'] and not q.GetNetname().startswith('unconnected')}
  connected=[q for ref in placed if ref!='J20' for q in fs[ref].Pads() if q.GetNetname() in nets]
  if not connected: connected=[q for ref in placed for q in fs[ref].Pads() if q.GetNetname() in nets]
  target=[sum(xy(q.GetPosition())[i] for q in connected)/len(connected) for i in [0,1]] if connected else [8,23]
 # Search all legal grid positions, optimize proximity of matching pad and actual route distance.
 best=None
 for ang in [0,90,180,270]:
  pos(r,0,0,ang);bb=bbox(f); rel=[(q.GetNetname(),xy(q.GetPosition())) for q in f.Pads() if q.GetNumber()]
  for ix in range(3,164):
   x=ix*.2
   for iy in range(3,154):
    y=iy*.2
    dist=(x-target[0])**2+(y-target[1])**2
    if best and dist>best[0]+5:continue
    box=[bb[0]+x,bb[1]+y,bb[2]+x,bb[3]+y]
    if not valid(box):continue
    # penalize orientation that puts pin 1 away from target
    pin=rel[0][1] if rel else [0,0]
    score=dist+.5*((x+pin[0]-target[0])**2+(y+pin[1]-target[1])**2)
    if best is None or score<best[0]:best=(score,x,y,ang)
 if best is None: raise RuntimeError('No placement for '+r)
 _,x,y,a=best;pos(r,x,y,a);placed.append(r);boxes[r]=bbox(f);print(r,x,y,a,'target',target,flush=True);save(r)
# verify fixed collisions as well
for r,bb in boxes.items():
 for s,cc in boxes.items():
  if r<s and not(bb[2]<=cc[0] or bb[0]>=cc[2] or bb[3]<=cc[1] or bb[1]>=cc[3]):print('OVERLAP',r,s,bb,cc)
json.dump({r:[*xy(f.GetPosition()),f.GetOrientationDegrees()] for r,f in fs.items()},open('placement.json','w'),indent=2)
p.SaveBoard('out/c1.kicad_pcb',b)
print('DONE')
