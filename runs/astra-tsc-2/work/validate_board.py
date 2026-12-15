"""Read-only KiCad audit of the actual exported board, compared to the solved circuit."""
import pcbnew as k,math,json,statistics,collections,re,sys,hashlib
from pathlib import Path
from export import read,layers
from math import hypot,ceil
from collections import Counter
data=read('solution.json')
pn=read('pins.json')
post=read('trials/checked-pads.json')
prj=read('out/c1.kicad_pro')
rf=[x['pattern'] for x in prj['net_settings']['netclass_patterns'] if x['netclass']=='RF50']
P=Path('out/c1.kicad_pcb')
b=k.LoadBoard(str(P))
init=k.LoadBoard('input/hardware/c1/c1.kicad_pcb')
assert all(Path('out',q.name).read_bytes()==q.read_bytes() for q in Path('input/hardware/c1').iterdir() if q.suffix in ('.kicad_pro','.kicad_sch','.net','.csv'))
assert len(b.GetFootprints())==78==len(init.GetFootprints())==len(pn)==len(post)
assert all(f.GetLayer()==k.F_Cu for f in b.GetFootprints())
assert b.GetCopperLayerCount()==6
def xy(v):return (v.x,v.y)
def mm(k):return round(k/1e6,6)
def center(w):return (round((150+w['x'])*1e6),round((100-w['y'])*1e6))
rects={}; padRecords=0
for c in data['prefix']:
    r=c['componentId']
    p,q=pn[r],post[r]
    angle=c['ccwRotationOffset']
    def rot(x,y):
        return {0:(x,y),90:(-y,x),180:(-x,-y),270:(y,-x)}[angle%360]
    for key in ('uuid','ref','footprint','value','dnp','flipped'):assert q[key]==p[key],(r,key)
    assert (angle-q['rotation'])%360==0 and tuple(round(i*1e6) for i in q['at'])==center(c['center'])
    assert len(p['pads'])==len(q['pads'])
    for start,end in zip(p['pads'],q['pads']):
        for key in ('uuid','number','net','pin','shape','sx','sy','drill','radius','polygon','layers'):
            assert start.get(key)==end.get(key),(r,key)
        assert rot(start['x'],start['y'])==(end['x'],end['y'])
        assert (start['rotation']+angle-end['rotation'])%360==0
        padRecords+=1
    if r!='J20':
        x,y=q['at']; l,bt,rt,t=q['court']
        rects[r]=(x+l,y-t,x+rt,y-bt)
assert padRecords==540
def rules(b):
    ans={}
    for f in b.GetFootprints():
        for z in f.Zones():
            a=z.Outline().Outline(0)
            ans[f.GetReference()]=[xy(a.CPoint(i)) for i in range(a.PointCount())]
    return ans
olds=rules(init);news=rules(b)
assert set(olds)==set(news)=={'J1','J2','J10'}
for r in olds:
    x,y=[round(i*1e6) for i in pn[r]['at']]
    nx,ny=[round(i*1e6) for i in post[r]['at']]
    a=math.radians(post[r]['rotation'])
    for u,v in olds[r]:
        px=nx+round(math.cos(a)*(u-x)+math.sin(a)*(v-y))
        py=ny+round(-math.sin(a)*(u-x)+math.cos(a)*(v-y))
        assert (px,py) in news[r],(r,px,py)
def gap(a,b):
    return hypot(max(0,a[0]-b[2],b[0]-a[2]),max(0,a[1]-b[3],b[1]-a[3]))
gaps=[gap(z,w) for i,z in enumerate(rects.values()) for w in list(rects.values())[i+1:]]
assert min(gaps)>0
j=next(f for f in b.GetFootprints() if f.GetReference()=='J20')
assert xy(j.GetPosition())==(150000000,100000000)
ring=sorted((int(p.GetNumber()),p) for p in j.Pads() if p.GetProperty()==k.PAD_PROP_CASTELLATED)
assert [n for n,p in ring]==list(range(1,57))
ground_lands=[p for p in j.Pads() if p.IsOnLayer(k.B_Cu) and not p.IsOnLayer(k.F_Cu)]
assert len(ground_lands)==6 and all(p.GetNetname()=='GND' for p in ground_lands)
edge={tuple(sorted((xy(q.GetStart()),xy(q.GetEnd())))) for q in b.GetDrawings() if q.GetLayer()==k.Edge_Cuts}
c0=[(133500000,84500000),(166500000,84500000),(166500000,115500000),(133500000,115500000)]
assert edge=={tuple(sorted([c0[i],c0[i-1]])) for i in range(4)}
cast_margin=999
for i,(no,p) in enumerate(ring):
    x,y=xy(p.GetPosition())
    assert x in (133500000,166500000) or y in (84500000,115500000)
    if i%14:assert round(hypot(x-ring[i-1][1].GetPosition().x,y-ring[i-1][1].GetPosition().y))==1270000
    bb=p.GetBoundingBox()
    area=tuple(map(mm,[bb.GetLeft(),bb.GetTop(),bb.GetRight(),bb.GetBottom()]))
    cast_margin=min(cast_margin,min(gap(area,v) for v in rects.values()))
assert cast_margin>=.50
expected=[]
for tr in data['traces']:
    prev=None
    for p in tr['route']:
        n=tr['connection_name']
        if p['route_type']=='via':
            expected.append(('via',n,center(p),round(tr['viaDiameter']*1e6),round(tr['viaDrill']*1e6)))
            prev=None
        else:
            if prev is not None and center(prev)!=center(p):
                expected.append(('seg',n,center(prev),center(p),round(p['width']*1e6),layers[p['layer']]))
            prev=p
actual=[];wires=[];vias=[]
for t in b.GetTracks():
    n=t.GetNetname()
    if isinstance(t,k.PCB_VIA):
        assert t.TopLayer()==k.F_Cu and t.BottomLayer()==k.B_Cu
        assert t.GetWidth(k.F_Cu)==300000 and t.GetDrillValue()==150000
        actual.append(('via',n,xy(t.GetPosition()),t.GetWidth(k.F_Cu),t.GetDrillValue()));vias.append(t)
    else:
        assert t.GetWidth()>=100000
        q=('seg',n,xy(t.GetStart()),xy(t.GetEnd()),t.GetWidth(),b.GetLayerName(t.GetLayer()))
        wires.append(q)
        actual.append(q)
assert Counter(expected)==Counter(actual)
def length(seg):return hypot(seg[2][0]-seg[3][0],seg[2][1]-seg[3][1])/1e6
def lengths(ss):return round(sum(length(s) for s in ss),6)
assert all((u[2][0]==u[3][0] or u[2][1]==u[3][1] or abs(u[2][0]-u[3][0])==abs(u[2][1]-u[3][1])) for u in wires)
zone={b.GetLayerName(z.GetLayer()):z for z in b.Zones()}
assert len(zone)==6
details={}
for m in layers.values():
    z=zone[m]
    ss=[t for t in wires if t[5]==m]
    details[m]={'zone':z.GetNetname(),'clearance_mm':mm(z.GetLocalClearance()),'filled_polygons':z.GetFilledPolysList(z.GetLayer()).OutlineCount(),'segments':len(ss),'length_mm':lengths(ss)}
assert zone['F.Cu'].GetLocalClearance()==150000 and zone['F.Cu'].GetNetname()=='GND'
assert zone['In1.Cu'].GetNetname()=='GND' and details['In1.Cu']['segments']==0
def ref_check(ss,layer):
    z=zone[layer]
    poly=z.GetFilledPolysList(z.GetLayer())
    tests=0;miss=0
    for s in ss:
        count=ceil(length(s)/.02)
        x,y=s[2];u,v=s[3];l=length(s)*1e6
        for i in range(count+1):
            for mult in (-.5,0,.5):
                px=round(x+(u-x)*i/count+mult*s[4]*(v-y)/l)
                py=round(y+(v-y)*i/count-mult*s[4]*(u-x)/l)
                tests+=1
                if not poly.Contains(k.VECTOR2I(px,py)):miss+=1
    return {'plane':layer,'net':z.GetNetname(),'samples':tests,'outside':miss}
rfd={}
for n in rf:
    ss=[w for w in wires if w[1]==n]
    nv=len([v for v in vias if v.GetNetname()==n])
    assert len(ss)>0 and nv==0 and all(s[5]=='F.Cu' and s[4]==199000 for s in ss)
    rfd[n]=dict(length_mm=lengths(ss),layer='F.Cu',width_mm=.199,vias=nv,reference=ref_check(ss,'In1.Cu'))
usb={}
for n in ['/MODEM_USB_DP','/MODEM_USB_DN']:
    ss=[w for w in wires if w[1]==n]
    usb[n]={'length_mm':lengths(ss),'vias':len([v for v in vias if v.GetNetname()==n]),'back_reference':ref_check([w for w in ss if w[5]=='B.Cu'],'In4.Cu')}
def getpin(ref,num):
    f=next(f for f in b.GetFootprints() if f.GetReference()==ref)
    return next(t for t in f.Pads() if t.GetNumber()==num)
def p_dist(p,q):
    a=p.GetPosition();z=q.GetPosition()
    return hypot(a.x-z.x,a.y-z.y)/1e6
caps=[]
for f in b.GetFootprints():
    r=f.GetReference()
    if not r.startswith('C'):continue
    a=getpin(r,'1')
    net=a.GetNetname()
    if net not in ['VIN','VDD_HOST_1V8','/SIM1_VOUT'] and not net.endswith(('HOST_DECA','HOST_DECD','MODEM_IO_1V8')):continue
    near=min((p for u in b.GetFootprints() if u.GetReference().startswith('U') for p in u.Pads() if p.GetNetname()==net),key=lambda p:p_dist(a,p))
    caps.append({'ref':r,'net':net,'dnp':f.IsDNP(),'nearest_pin':near.GetParentFootprint().GetReference()+'.'+near.GetNumber(),'mm':round(p_dist(a,near),6)})
caps.sort(key=lambda q:int(q['ref'][1:]))
med=lambda items:round(statistics.median(t['mm'] for t in items),6)
b.BuildConnectivity(); assert b.GetConnectivity().GetUnconnectedCount(False)==0
report=read('drc.json')
assert not any(report[k] for k in ['violations','unconnected_items','schematic_parity'])
result={'placement':{'footprints':len(pn),'top':len(pn),'bottom':0,'dnp':sum(f['dnp'] for f in pn.values()),'pad_records_matched':padRecords,'castellations':len(ring),'bottom_ground_lands':len(ground_lands),'pitch_mm':1.27,'min_courtyard_to_castellation_mm':round(cast_margin,6),'minimum_courtyard_gap_mm':round(min(gaps),6),'visible_reference_fields_on_silkscreen':sum(f.Reference().IsVisible() and f.Reference().GetLayer()==k.F_SilkS for f in b.GetFootprints()),'keepouts_checked':sorted(olds)},
 'routing':{'vias':len(vias),'via_diameter_mm':.30,'drill_mm':.15,'ground_vias':sum(t.GetNetname()=='GND' for t in vias),'stitching_vias':sum('stitch' in t for t in data['traces']),'track_length_mm':lengths(wires),'segments':len(wires),'width_min_mm':mm(min(q[4] for q in wires)),'width_max_mm':mm(max(q[4] for q in wires)),'layer_details':details,'export_match':True},
 'rf':{'nets':rfd,'all_rf_length_mm':lengths([q for q in wires if q[1] in rf]),'vias':0,'gap_mm':.15,'series_2_4ghz_length_mm':lengths([q for q in wires if q[1] in rf and q[1].startswith('/Host') and q[2][0]==q[3][0]])},
 'usb':usb,'decoupling':{'count':len(caps),'median_mm':med(caps),'populated_median_mm':med([q for q in caps if not q['dnp']]),'max_mm':max(t['mm'] for t in caps),'measurements':caps},
 'board_sha256':hashlib.sha256(P.read_bytes()).hexdigest()}
Path('verification.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({**result,'decoupling':dict(result['decoupling'],measurements=None)},indent=1))
