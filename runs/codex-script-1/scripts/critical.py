from common import *
b=p.LoadBoard(str(ROOT/'checkpoints/packed.kicad_pcb'));fps={f.GetReference():f for f in b.GetFootprints()}
for r,x,y,a in [('C34',22.6,13.5,90),('C37',24,13.75,90),('C33',21,15.1,180),('L3',20.8,16.9,270),('FB2',20.8,20.0,270),('C35',21,18.7,180),('C36',21,21.2,180),('C39',19.87,19.5,90),('C22',1.3,5.2,90),('R26',6.7,1.5,90),('U8',27.0,26.0,270),('R80',31.4,5.6,0),('R81',31.4,3.8,90)]:
 f=fps[r];f.SetOrientationDegrees(a);f.SetPosition(v(x,y));f.Reference().SetPosition(v(x,y))
def pad(r,n):return next(x for x in fps[r].Pads() if x.GetNumber()==str(n))
def route(r,n,other,op,mid=[],width=.127):
 a=pad(r,n);c=pad(other,op);assert a.GetNetCode()==c.GetNetCode(),(r,n,other,op)
 track(b,a.GetNetCode(),[xy(a.GetPosition())]+mid+[xy(c.GetPosition())],width)
 frame(b,'route',f'{r}.{n} to {other}.{op}')
route('U3',35,'J1',1,[(3.7,20.5),(4.2,21.0)],.199)
route('U10','B9','J10',1,[(30.3,2.7),(30.3,6.6),(30.0,6.9),(29.0,6.9),(28.9,7.0)],.199)
route('U5',31,'L4',1,[],.199)
route('L4',2,'L5',1,[],.199)
route('L4',2,'C40',1,[(25.3,13.2)],.199)
route('L5',2,'L6',1,[(25.0,11.8)],.199)
route('L5',2,'C41',1,[(25.48,12.0)],.199)
route('L6',2,'J2',1,[(22.9,11.12)],.199)
route('L6',2,'C42',1,[(23.03,11.25)],.199)
route('Y1',1,'U5',34,[(21.45,14.1),(21.84,14.49),(24.1,14.49)])
route('Y1',3,'U5',35,[(19.65,12.5),(19.65,14.38),(20.0,14.73),(23.7,14.73)])
route('Y2',1,'U5',1,[(23.3,22.25)])
route('Y2',2,'U5',2,[(22.65,26.05),(23.7,25.0)])
route('U5',46,'L3',1,[(21.65,17.0),(21.65,16.2)],.20)
route('L3',2,'U5',45,[(21.8,17.6),(22.0,17.4)],.20)
route('L3',2,'C35',1,[(21.32,18.12)],.20)
route('C35',1,'FB2',1,[(21.32,19.16)],.20)
route('U5',43,'FB2',2,[(21.85,18.2),(21.85,19.79),(21.32,20.32)],.18)
route('FB2',2,'C36',1,[(20.8,20.68)],.18)
route('FB2',2,'C39',1,[(20.5,20.32)],.18)
route('U5',33,'C37',1,[(24.5,14.7),(24.7,14.5),(24.7,14.07)],.127)
# The buck switch node stays on the surface; the bulk rail is distributed on In3.
route('U1',5,'L1',1,[(6.85,27.2),(7.15,26.9)],.35)
route('L1',2,'C9',1,[(10.25,24.775),(9.375,23.9)],.5)
route('U1',6,'L1',2,[(6.3,26.7),(6.3,25.5),(7.1,24.7),(10.25,24.7)],.127)
route('U1',2,'C1',1,[(4.1,27.2),(3.9,27.4)],.2)

# The USB pair runs on B.Cu over the continuous In4 ground reference.
for num,y in [(59,7.2),(60,8.4)]:
 a=pad('U3',num);track(b,a.GetNetCode(),[xy(a.GetPosition()),(6.5,y)],.15);via(b,a.GetNetCode(),(6.5,y))
track(b,pad('U3',59).GetNetCode(),[(6.5,7.2),(6.8,6.9),(6.8,6.224),(10.724,2.3),(20.445,2.3),(20.945,1.8),(20.945,0)],.15,p.B_Cu)
track(b,pad('U3',60).GetNetCode(),[(6.5,8.4),(6.1,8.0),(6.1,6.1),(10.2,2.0),(19.175,2.0),(19.675,1.5),(19.675,0)],.15,p.B_Cu)
frame(b,'route','USB pair on B.Cu over In4 GND')
for r in ['J1','J2','J10']:
 for x in fps[r].Pads():
  if x.GetNumber():x.SetLocalClearance(p.FromMM(.15))
save(b,'checkpoints/critical.kicad_pcb');save(b)
