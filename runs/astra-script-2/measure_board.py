"""Measure the saved module directly with the KiCad 10 Python API. Run from the contest directory."""
import collections, csv, hashlib, json, math, re, statistics
from pathlib import Path
import pcbnew as k
from prep import board_sections,connectivity

root=Path.cwd()
output=root/'out'
original=root/'hardware/c1'
review=root/'review'
boardfile=output/'c1.kicad_pcb'
source=original/boardfile.name
for glob in ('*.kicad_pro','*.kicad_sch','*.net','c1-bom.csv','*-lib-table'):
    for path in original.glob(glob):
        assert path.read_bytes()==(output/path.name).read_bytes(),path
def settings(path):
    return [s for s in board_sections(path) if s[1] in {'layers','general','setup','net_class','netclass'}]
assert settings(source)==settings(boardfile)
parked=k.LoadBoard(str(source))
parked.BuildConnectivity()
original_opens=parked.GetConnectivity().GetUnconnectedCount(False)
board=k.LoadBoard(str(boardfile))
board.BuildConnectivity()
assert board.GetConnectivity().GetUnconnectedCount(False)==0
assert connectivity(parked)==connectivity(board)
def named_nets(b):
    return sorted(n.GetNetname() for n in b.GetNetsByNetcode().values() if n.GetNetname())
assert named_nets(parked)==named_nets(board)
fp={f.GetReference():f for f in board.GetFootprints()}
assert all(not f.IsFlipped() and f.GetLayer()==k.F_Cu for f in fp.values())
assert len(fp)==78 and board.GetCopperLayerCount()==6
nm=1_000_000
def point(p):return (p.x,p.y)
def xy(item):return point(item.GetPosition())
def mm(d):return round(d/nm,6)
def net(item):return item.GetNetname().split('/')[-1]
def bbox(item):
    b=item.GetBoundingBox()
    return b.GetLeft(),b.GetTop(),b.GetRight(),b.GetBottom()
def rectgap(a,b):
    return max(a[0]-b[2],b[0]-a[2],a[1]-b[3],b[1]-a[3])
def courtyard(f):
    r=[bbox(i) for i in f.GraphicalItems() if i.GetLayer()==k.F_CrtYd]
    return (min(a[0] for a in r),min(a[1] for a in r),max(a[2] for a in r),max(a[3] for a in r))
edges=[s for s in board.GetDrawings() if s.GetLayer()==k.Edge_Cuts]
assert len(edges)==4
corners=[(100,75),(133,75),(133,106),(100,106)]
lines={frozenset((point(s.GetStart()),point(s.GetEnd()))) for s in edges}
assert lines=={frozenset(((x*nm,y*nm),(u*nm,v*nm))) for (x,y),(u,v) in zip(corners,corners[1:]+corners[:1])}
j20=fp['J20']
assert j20.GetFPIDAsString()=='fiumaralabs:SOM_C1_CarrierPads_56'
pins={int(p.GetNumber()):p for p in j20.Pads() if p.GetDrillSize().x}
bottom=[(r,p) for r,f in fp.items() for p in f.Pads() if p.IsOnLayer(k.B_Cu) and not p.IsOnLayer(k.F_Cu)]
assert len(bottom)==6 and all(r=='J20' and net(p)=='GND' and point(p.GetSize())==(1500000,1500000) for r,p in bottom)
assert len(pins)==56
pin_map={int(i):n for i,n in re.findall(r'^\| (\d+) \| (\S+) \|', (root/'docs/c1/pin-map.md').read_text().split('## Edge contacts')[-1],re.M)}
assert len(pin_map)==56
for i in range(1,57):
    p=pins[i]
    side=(i-1)//14
    assert xy(p)[side%2]==nm*[100,106,133,75][side]
    if (i-1)%14:
        idx=1-side%2
        assert xy(p)[idx]-xy(pins[i-1])[idx]==[1,1,-1,-1][side]*1270000
    assert point(p.GetDrillSize())==(650000,650000)
    assert point(p.GetSize())==(2000000,1000000)
    assert ('NC' if net(p).startswith('unconnected-') else net(p))==pin_map[i],(i,net(p),pin_map[i])
keep=sorted((rectgap(courtyard(f),bbox(p)),r,i) for r,f in fp.items() if r!='J20' for i,p in pins.items())
assert keep[0][0]>=500000,keep[:4]
print('keep-in',keep[:5])
metrics=dict(board_sha256=hashlib.sha256(boardfile.read_bytes()).hexdigest(),outline_mm=[33,31],area_mm2=1023,stack='JLC06161H-3313',copper_layers=6,thickness_mm=1.6,
  top_footprints=len(fp),bottom_footprints=0,bottom_ground_lands=len(bottom),castellations=len(pins),pitch_mm=1.27,castellation_drill_mm=0.65,
  pin_map_matches=56,min_castellation_keep_in_mm=mm(keep[0][0]),closest_courtyards=sorted({r for g,r,i in keep if g==keep[0][0]}),
  initial_unconnected=original_opens,named_nets=len(named_nets(board)),netlist_and_pad_assignments_unchanged=True,project_and_setup_unchanged=True)
vias=[v for v in board.GetTracks() if isinstance(v,k.PCB_VIA)]
tracks=[t for t in board.GetTracks() if not isinstance(t,k.PCB_VIA)]
assert all(v.GetViaType()==k.VIATYPE_THROUGH for v in vias)
sizes=collections.Counter((v.GetWidth(k.F_Cu),v.GetDrillValue()) for v in vias)
via_legend=[dict(diameter_mm=mm(d),drill_mm=mm(h),count=count) for (d,h),count in sorted(sizes.items())]
capped=[v for v in vias if v.GetCappingMode()==k.CAPPING_MODE_CAPPED]
assert len(capped)==5 and all(v.GetFillingMode()==k.FILLING_MODE_FILLED and net(v)=='GND' for v in capped)
# Test the via drill centres against actual KiCad copper pads, including the bottom lands.
via_pad=[]
for v in vias:
    for r,f in fp.items():
        for p in f.Pads():
            if (p.IsOnLayer(k.F_Cu) or p.IsOnLayer(k.B_Cu)) and p.HitTest(v.GetPosition(),0):
                via_pad.append((v,r,p.GetNumber()))
assert len(via_pad)==5 and all(v in capped and r=='U5' and i=='49' for v,r,i in via_pad)
vip=[dict(ref='U5.49',x_mm=mm(x),y_mm=mm(y),net='GND',filled=True,capped=True) for x,y in sorted(map(xy,capped))]
def length(ts):return mm(sum(t.GetLength() for t in ts))
def netstats(name):
    seg=[t for t in tracks if net(t)==name]
    return dict(length_mm=length(seg),vias=sum(net(v)==name for v in vias),layers=sorted(set(board.GetLayerName(t.GetLayer()) for t in seg)),widths_mm=sorted(set(mm(t.GetWidth()) for t in seg)))
layerstats={}
for l in (k.F_Cu,k.In1_Cu,k.In2_Cu,k.In3_Cu,k.In4_Cu,k.B_Cu):
    ts=[t for t in tracks if t.GetLayer()==l]
    zs=[z for z in board.Zones() if z.GetLayer()==l]
    assert all(z.IsFilled() for z in zs)
    layerstats[board.GetLayerName(l)]=dict(segments=len(ts),length_mm=length(ts),zones=[z.GetNetname() for z in zs])
    if l in (k.In1_Cu,k.In4_Cu):
        assert len(ts)==0 and len(zs)==1 and net(zs[0])=='GND' and zs[0].GetFilledPolysList(l).OutlineCount()==1
for t in tracks:
    dx=abs(t.GetStart().x-t.GetEnd().x)
    dy=abs(t.GetStart().y-t.GetEnd().y)
    assert (dx==0 or dy==0 or dx==dy) and (dx or dy)
    assert abs(t.GetLength()-math.hypot(dx,dy))<1.1
metrics.update(vias=len(vias),via_sizes=via_legend,ground_vias=sum(net(v)=='GND' for v in vias),filled_and_capped_vias=vip,via_in_pad_count=len(via_pad),
  segments=len(tracks),track_length_mm=length(tracks),min_track_mm=min(mm(t.GetWidth()) for t in tracks),layers=layerstats,filled_zones=len(board.Zones()))
print(len(vias),via_legend,len(tracks),length(tracks),layerstats)
project=json.loads((output/'c1.kicad_pro').read_text())
classes=project['net_settings']
rf_class=next(c for c in classes['classes'] if c['name']=='RF50')
rf_names=[p['pattern'].split('/')[-1] for p in classes['netclass_patterns'] if p['netclass']=='RF50']
assert len(rf_names)==6 and rf_class['clearance']==.15 and rf_class['track_width']==.199
reference=next(z for z in board.Zones() if z.GetLayer()==k.In1_Cu)
rf={n:netstats(n) for n in rf_names}
for n,stats in rf.items():
    assert stats['vias']==0 and stats['layers']==['F.Cu'] and stats['widths_mm']==[.199]
    samples=off=0
    for t in tracks:
        if net(t)!=n:continue
        assert 'RF50' in t.GetNetClassName()
        x,y=point(t.GetStart())
        u,v=point(t.GetEnd())
        l=math.hypot(u-x,v-y)
        intervals=math.ceil(l/20000)
        for i in range(intervals+1):
            for frac in [0,-.5,-.25,.25,.5]:
                a=round(x+(u-x)*i/intervals+(v-y)*frac*t.GetWidth()/l)
                b=round(y+(v-y)*i/intervals-(u-x)*frac*t.GetWidth()/l)
                samples+=1
                if not reference.HitTestFilledArea(k.In1_Cu,k.VECTOR2I(a,b),0):off+=1
    stats.update(in1_gnd_samples=samples,in1_gnd_misses=off)
    print(n,stats)
assert all(s['in1_gnd_misses']==0 for s in rf.values())
ble=rf_names[2:]
assert set(ble)=={'HOST_RF','RF_MATCH1','RF_MATCH2','BLE_UFL'}
ble_main=length([t for t in tracks if net(t) in ble and t.GetStart().x==t.GetEnd().x])
usb={n:netstats(n) for n in ['MODEM_USB_DP','MODEM_USB_DN']}
metrics.update(rf=rf,rf_width_mm=.199,rf_clearance_mm=.15,rf_vias=0,rf_total_mm=round(sum(v['length_mm'] for v in rf.values()),6),
  ble_main_copper_mm=ble_main,ble_all_copper_mm=round(sum(rf[n]['length_mm'] for n in ble),6),
  usb=usb,usb_skew_mm=round(abs(usb['MODEM_USB_DP']['length_mm']-usb['MODEM_USB_DN']['length_mm']),6),
  buck_switch=netstats('U1_SW'))
# Choose the owning IC by function, then its nearest power pin on the same net.
ic_for_cap={**{i:'U3' for i in (1,2,3,4,5,6,7,22,26)},8:'U1',9:'U1',**{i:'U5' for i in (30,31,32,33,34,35,36,37,39)},43:'U8',80:'U10',81:'U10'}
decap=[]
for i,ic in sorted(ic_for_cap.items()):
    ref='C'+str(i)
    cap=fp[ref]
    p=next(p for p in cap.Pads() if p.GetNumber()=='1')
    d,pin=min((math.dist(xy(p),xy(q)),q.GetNumber()) for q in fp[ic].Pads() if q.GetNetname()==p.GetNetname())
    ground=next(q for q in cap.Pads() if net(q)=='GND')
    gv=min(math.dist(xy(ground),xy(v)) for v in vias if net(v)=='GND')
    decap.append(dict(cap=ref,value=cap.GetValue(),rail=net(p),ic_pin=ic+'.'+pin,mm=mm(d),ground_pad_to_nearest_ground_via_mm=mm(gv),dnp=cap.IsDNP()))
with (review/'decoupling.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=decap[0].keys());w.writeheader();w.writerows(decap)
metrics.update(decoupling_count=len(decap),decoupling_median_mm=round(statistics.median(d['mm'] for d in decap),6),
  decoupling_base_only_median_mm=round(statistics.median(d['mm'] for d in decap if not d['dnp']),6),
  decoupling_ground_via_median_mm=round(statistics.median(d['ground_pad_to_nearest_ground_via_mm'] for d in decap),6))
print('Decoupling',len(decap),metrics['decoupling_median_mm'],metrics['decoupling_ground_via_median_mm'])
(review/'board-metrics.json').write_text(json.dumps(metrics,indent=2)+'\n')
