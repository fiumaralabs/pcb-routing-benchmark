# Reconstruct a clean reveal (placement -> routing -> pour) from the final board, on temp copies only.
import pcbnew,sys,json,subprocess,os
FINAL='stages/final2.kicad_pcb'; PARK='hardware/c1/c1.kicad_pcb'
fr=json.load(open('/tmp/recon_plan.json')) if False else None
start=len([f for f in os.listdir('frames') if f.endswith('.svg')])
T0=int(open('.t0').read()); import time
order_fp=['J20','U3','J1','C1','C4','C5','C6','C7','C2','C3','R66','R67','Q1','R21','R22','R23','C23','C24','C25','C26','U1','C8','C30','L1','C9',
 'R74','R75','R27','R26','R25','R24','C29','C28','C27','C22','R72','R70','R71','U5','Y1','Y2','L3','C35','FB2','C31','C32',
 'L4','L5','L6','C40','C41','C42','J2','U10','J10','U8','C33','R69','R68','C43','R73','C34','C36','C37','C39','R30','C44','R33','C45',
 'R90','R91','R34','R31','R32','C80','C81','R80','R81']
fin=pcbnew.LoadBoard(FINAL); park=pcbnew.LoadBoard(PARK)
assert len(order_fp)==78 and set(order_fp)=={f.GetReference() for f in fin.GetFootprints()}
RF=['/Modem and SIM/LTE_ANT','/GNSS/GNSS_ANT','/Host and flash/HOST_RF','/Host and flash/RF_MATCH1','/Host and flash/RF_MATCH2','/Host and flash/BLE_UFL']
nets={}
stitch=[]
for t in fin.GetTracks():
    n=t.GetNetname()
    if n=='GND' and t.Type()==pcbnew.PCB_VIA_T and not any(abs(t.GetPosition().x/1e6-x)<0.01 and abs(t.GetPosition().y/1e6-y)<0.01 for x,y in []):
        pass
    nets.setdefault(n,[]).append(t.m_Uuid.AsString())
def netlen(n): return sum(t.GetLength() for t in fin.GetTracks() if t.GetNetname()==n)
others=sorted([n for n in nets if n not in RF and n!='GND'],key=netlen)
route_order=RF+others+['GND']
zk=lambda z: f'{z.GetFirstLayer()}-{z.GetAssignedPriority()}'
zones=sorted([zk(fin.GetArea(i)) for i in range(fin.GetAreaCount()) if not fin.GetArea(i).GetIsRuleArea()],key=lambda s:(-int(s.split('-')[1]),int(s.split('-')[0])))
k=start
def emit(b,phase,step,fill=False):
    global k
    if fill: pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    p=f'/tmp/recon_{k}.kicad_pcb'; pcbnew.SaveBoard(p,b)
    subprocess.run(['kicad-cli','pcb','export','svg','--layers','F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Silkscreen,Edge.Cuts,F.Fab','--mode-single','--fit-page-to-board','--exclude-drawing-sheet','-o',f'frames/{k:04d}.svg',p],capture_output=True)
    b.BuildConnectivity()
    placed=sum(1 for f in b.GetFootprints() if 83<f.GetPosition().x/1e6<117 and 83<f.GetPosition().y/1e6<117)
    vias=sum(1 for t in b.GetTracks() if t.Type()==pcbnew.PCB_VIA_T)
    un=b.GetConnectivity().GetUnconnectedCount(False)
    open('frames/log.jsonl','a').write(json.dumps({'frame':k,'t':int(time.time())-T0,'phase':phase,'step':step,'placed':placed,'vias':vias,'unrouted':un,'reconstructed':True})+'\n')
    os.remove(p); k+=1
def board(nplaced, shown_tracks, nzones):
    b=pcbnew.LoadBoard(FINAL)
    pos={f.GetReference():(f.GetPosition(),f.GetOrientation()) for f in park.GetFootprints()}
    for f in b.GetFootprints():
        if f.GetReference() not in order_fp[:nplaced]:
            p,o=pos[f.GetReference()]; f.SetPosition(p); f.SetOrientation(o)
    rm=[b.GetArea(i) for i in range(b.GetAreaCount()) if not b.GetArea(i).GetIsRuleArea() and zk(b.GetArea(i)) not in zones[:nzones]]
    for z in rm: b.Delete(z)
    for t in [t for t in b.GetTracks() if t.m_Uuid.AsString() not in shown_tracks]: b.Delete(t)
    return b
# placement: 2 parts per frame
for n in range(2,79,2):
    emit(board(n,set(),0),'place',f'reconstructed placement {n}/78: '+','.join(order_fp[max(0,n-2):n]))
# routing: one net per frame (small nets batched)
shown=set(); batch=[]
for i,n in enumerate(route_order):
    shown|=set(nets[n]); batch.append(n)
    if len(batch)>=1 and (len(nets[n])>3 or len(batch)>=2 or i==len(route_order)-1):
        emit(board(78,shown,0),'route','reconstructed route: '+', '.join(x.split('/')[-1] for x in batch)); batch=[]
for z in range(1,len(zones)+1):
    emit(board(78,shown,z),'pour',f'reconstructed pour {z}/{len(zones)}',fill=True)
print('frames now',k)
