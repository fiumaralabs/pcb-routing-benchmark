"""Measure the saved design exported by measure.py and the saved filled polygons."""
from islands import *
from describe import bbox
from pathlib import Path
from statistics import median
from hashlib import sha256
from math import hypot,dist
from collections import Counter,defaultdict
import csv
def read(name):return json.loads(Path(name).read_text())
board=Path("out/c1.kicad_pcb").read_text()
for source in ['hardware/c1/c1.kicad_pcb']:
 assert Path(source).read_text().split('(stackup')[1].split('(pad_to_mask_clearance')[0]==board.split('(stackup')[1].split('(pad_to_mask_clearance')[0]
m,tr=read('work/measured.json')
orig,old=read('work/parked.json')
assert not old and m.keys()==orig.keys()
assert board.count('\n\t(segment\n')+board.count('\n\t(via\n')==len(tr)
edge=re.findall(r'\n\t\(gr_line\s+\(start (.*?)\)\s+\(end (.*?)\)\s+\(stroke[^"]*?\(layer "Edge.Cuts"\)',board)
assert set(edge)=={('0 0','33 0'),('33 0','33 31'),('33 31','0 31'),('0 31','0 0')}
assert re.findall(r'\(\d+ "([^"]+\.Cu)" ',board.split('(setup')[0])==layers
assert board.count('\n\t(zone\n')==9
assert '(thickness 1.6)' in board
assert '(footprint "fiumaralabs:SOM_C1_CarrierPads_56"' in board
assert board.count('(layers "F.Cu" "B.Cu")')>=183
assert board.count('(layer "Edge.Cuts")')==4
assert '(tenting\n\t\t\t(front yes)\n\t\t\t(back yes)' in board
for f in [*Path('out').glob('*.kicad_sch'),Path('out/c1.kicad_pro'),Path('out/c1-bom.csv'),Path('out/c1.net')]:
 assert f.read_bytes()==Path('hardware/c1',f.name).read_bytes()
assert {f['layer'] for f in m.values()}=={'F.Cu'}
bom={row['Reference']:row for row in csv.DictReader(open('out/c1-bom.csv'))}
assert bom.keys()==m.keys() and len(m)==78
dnp=[k for k,d in bom.items() if d['DNP']]
j=m['J20']['pads']
th=[p for p in j if p[11]]
thermal=[p for p in j if p[10] and not p[9]]
assert len(th)==56 and len(thermal)==6 and all(p[1]=='GND' for p in thermal)
assert all(p[9] and p[10] and p[11]==0.65 for p in th)
pinmap=dict(re.findall(r'^\| (\d+) \| (\S+) \| ',Path('docs/c1/pin-map.md').read_text().split('## Edge contacts')[-1],re.M))
assert {p[0]:short(p[1]) for p in th}==pinmap
for i,p in enumerate(th):
 k=i%14
 assert str(i+1)==p[0] and dist(p[2:4],[(0,7.245+1.27*k),(6.245+1.27*k,31),(33,23.755-1.27*k),(24.755-1.27*k,0)][i//14])<1e-6
for p,q in zip(j,orig['J20']['pads']):
 assert p[:2]==q[:2] and p[8:]==q[8:]
 assert max(abs(p[i]-q[i]-m['J20']['p'][i%2]+orig['J20']['p'][i%2]) for i in range(2,8))<.000002
pads={}
gaps=[]
for r,f in m.items():
 assert sorted((p[0],p[1]) for p in f['pads'])==sorted((p[0],p[1]) for p in orig[r]['pads'])
 for p in f['pads']:
  k=r+'.'+p[0]
  while k in pads:k+='_'
  pads[k]=p[1:]
  assert p[1]==P[k][0] and max(abs(a-b) for a,b in zip(p[2:],P[k][1:]))<.000002
 if r=='J20':continue
 assert all(not p[10] for p in f['pads'])
 l,t,h,b=bbox(f['ct'])
 assert l>=0 and t>=0 and h<=33 and b<=31
 for p in th:
  L,T,H,B=p[4:8]
  gaps.append((round(hypot(max(0,l-H,L-h),max(0,t-B,T-b)),6),r,p[0]))
assert min(gaps)[0]>=.5
vias=[a for a in tr if a[-1]]
segs=[a for a in tr if not a[-1]]
assert all(min(abs(X-x),abs(Y-y),abs(abs(X-x)-abs(Y-y)))<.000002 for n,ly,x,y,X,Y,w,h in segs)
assert min(s[-2] for s in segs)>=.1
assert {(s[-2],s[-1]) for s in vias}=={(.3,.15)}
def length(tt):return sum(hypot(X-x,Y-y) for n,ly,x,y,X,Y,w,h in tt)
vianets=Counter(n for n,ly,x,y,X,Y,w,h in vias)
lengths={}
for layer in layers:
 ss=[s for s in segs if s[1]==layer]
 lengths[layer]={'segments':len(ss),'length_mm':round(length(ss),6)}
smd=[]
for k,(nn,a,b,l,t,r,z,sh,fr,ba,dr,rd) in pads.items():
 if dr:continue
 pad=rec(l,t,r,z,min(r-l,z-t)/2 if sh in [0,2] else rd if sh==4 else 0)
 for n,L,x,y,X,Y,w,h in vias:
  if x<l-1 or x>r+1 or y<t-1 or y>z+1:continue
  gap=pad.distance(Point(x,y))
  smd.append((round(gap-h/2,6),round(gap-w/2,6),k,x,y,n))
assert min(smd)[1]>0
pl=defaultdict(list)
for net,layer,p in zones():pl[net,layer].append(p)
planes={k:unary_union(seq) for k,seq in pl.items()}
ref=planes['GND','In1.Cu']
gd=planes['GND','F.Cu']
via_contacts=Counter()
few=[]
for n,ly,x,y,X,Y,w,h in vias:
 v=Point(x,y)
 contacts={l for (nn,l),pol in planes.items() if nn==n and pol.distance(v)<w/2}
 contacts.update(l for nn,l,a,b,c,d,sw,_ in segs if n==nn and LineString([(a,b),(c,d)]).distance(v)<(sw+w)/2-1e-6)
 via_contacts[len(contacts)]+=1
 if len(contacts)<2:few.append((n,x,y,sorted(contacts)))
print('Layers per via',via_contacts,'less than 2',few[:10])
print('Closest via',min(smd))
assert not few and pads[min(smd)[2]][0]==min(smd)[-1]
rf={}
for net in ['LTE_ANT','GNSS_ANT','HOST_RF','RF_MATCH1','RF_MATCH2','BLE_UFL']:
 tt=[s for s in segs if short(s[0])==net]
 assert tt and all(s[1]=='F.Cu' and s[-2]==.199 for s in tt) and not any(short(s[0])==net for s in vias)
 geom=unary_union([LineString([(x,y),(X,Y)]).buffer(w/2,quad_segs=48) for n,ly,x,y,X,Y,w,h in tt])
 assert ref.covers(geom)
 assert min(geom.distance(Point(x,y))-h/2 for n,ly,x,y,X,Y,w,h in vias)>0
 assert min(geom.distance(Point(p[2],p[3]))-p[11]/2 for p in th)>0
 assert .14999<=gd.distance(geom)<=.151
 main=[t for t in tt if t[4]!=28.43]
 rf[net]=dict(length_mm=round(length(tt),6),mainline_mm=round(length(main),6),width_mm=.199,min_front_ground_gap_mm=round(gd.distance(geom),6),layer='F.Cu',vias=0,in1_ground_coverage_percent=100)
usb={}
for n in ('MODEM_USB_DP','MODEM_USB_DN'):
 ss=[s for s in tr if short(s[0])==n]
 assert ss and all(s[1]=='F.Cu' and s[-2]==.15 and not s[-1] for s in ss)
 usb[n]=length(ss)
dec=[]
for r in sorted([a for a in m if a.startswith('C')],key=lambda s:int(s[1:])):
 n,x,y,*_=pads[r+'.1']
 if short(n) not in {'VIN','VDD_HOST_1V8','HOST_DECA','HOST_DECD','MODEM_IO_1V8','SIM1_VOUT'}:continue
 assert pads[r+'.2'][0]=='GND'
 d,k=min((hypot(a-x,b-y),k) for k,(nn,a,b,*_) in pads.items() if nn==n and k.startswith('U'))
 target={'C32':'U5.22'}.get(r,k)
 assert pads[target][0]==n
 dec.append(dict(capacitor=r,value=m[r]['v'],net=short(n),dnp=r in dnp,cap_pad=1,nearest_ic_pad=k,distance_mm=round(d,5),assigned_ic_pad=target,assigned_distance_mm=round(dist([x,y],pads[target][1:3]),5)))
with open('decoupling.csv','w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=dec[0].keys());w.writeheader();w.writerows(dec)
log=[json.loads(line) for line in Path('frames/log.jsonl').read_text().splitlines()]
assert len(log)==len(list(Path('frames').glob('*.svg')))==260
assert all(l['frame']==i and Path(f'frames/{i:04}.svg').stat().st_size>10000 and not l.get('reconstructed') for i,l in enumerate(log,1))
assert all(a['t']<=b['t'] for a,b in zip(log,log[1:]))
assert log[-1]['placed']==78 and log[-1]['vias']==len(vias) and log[-1]['unrouted']==0
drc=read('drc.json')
for rep in [drc,read('logs/drc-refill.json')]:
 assert rep['violations']==rep['unconnected_items']==rep['schematic_parity']==[]
assert len(read('prep-drc.json')['unconnected_items'])==log[0]['unrouted']==315
ble=[v for n,v in rf.items() if n not in ('GNSS_ANT','LTE_ANT')]
summary=dict(
 board='out/c1.kicad_pcb',sha256=sha256(board.encode()).hexdigest(),kicad_version=drc['kicad_version'],
 initial_unconnected=315,unconnected=0,errors=0,warnings=0,schematic_parity=0,
 drc=dict(report='drc.json',refilled_report='logs/drc-refill.json',severity='all',exclusions=0,project_and_schematics_unchanged=True,ignored_checks=[v['key'] for v in drc['ignored_checks']]),
 width_mm=33,height_mm=31,area_mm2=1023,stackup='JLC06161H-3313',thickness_mm=1.6,copper_layers=6,
 footprints=len(m),top_footprints=78,bottom_footprints=0,dnp=dnp,pad_net_assignments_checked=len(pads),
 castellations=len(th),per_side=14,pitch_mm=1.27,pin_map_matches=True,bottom_ground_lands=len(thermal),
 min_courtyard_to_castellation_mm=min(gaps)[0],closest_courtyard=[min(gaps)[1],'J20.'+min(gaps)[2]],
 segments=len(segs),track_length_mm=round(length(segs),6),track_length_method='Sum of planar segment lengths, excluding pads, fills and via barrels',tracks_by_layer=lengths,
 min_track_width_mm=min(s[-2] for s in segs),zones=9,vias=len(vias),via_diameter_mm=.3,via_drill_mm=.15,
 via_counts=dict(GND=vianets['GND'],VIN=vianets['VIN'],VDD_HOST_1V8=vianets['VDD_HOST_1V8'],other=len(vias)-vianets['GND']-vianets['VIN']-vianets['VDD_HOST_1V8']),
 vias_in_smd_pads=0,min_via_drill_to_smd_mm=min(smd)[0],min_via_annulus_to_smd_mm=min(smd)[1],closest_smd_pad=min(smd)[2],via_tenting='both sides', via_layer_contact_counts=dict(via_contacts),
 rf_vias=0,rf=rf,ble_mainline_mm=round(sum(v['mainline_mm'] for v in ble),6),ble_including_shunts_mm=round(sum(v['length_mm'] for v in ble),6),
 usb=dict(dp_mm=round(usb['MODEM_USB_DP'],6),dn_mm=round(usb['MODEM_USB_DN'],6),length_delta_mm=round(abs(usb['MODEM_USB_DP']-usb['MODEM_USB_DN']),6),width_mm=.15,layer='F.Cu',vias=0),
 decoupling_median_mm=median(d['distance_mm'] for d in dec),decoupling_count=len(dec),
 decoupling_method='XY distance from the capacitor supply pad center to the nearest IC pad center on that supply or bypass net, including bulk, regulator and DNP parts. See decoupling.csv.',
 decoupling_assigned_median_mm=median(d['assigned_distance_mm'] for d in dec),decoupling_fitted_median_mm=median(d['distance_mm'] for d in dec if not d['dnp']),
 frames=len(log),frames_by_phase=dict(Counter(l['phase'] for l in log)),reconstructed=False,last_frame_seconds=log[-1]['t'],heypcb_cost_usd=0)
Path('logs/metrics.json').write_text(json.dumps(summary,indent=2)+'\n')
print('Measurements saved')
