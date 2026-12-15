"""Read-only KiCad checks of the exported, filled board against the input."""
from collections import Counter,defaultdict
from pathlib import Path
import math,sys,statistics,json,hashlib
import pcbnew as k
from convert import loads,dumps,get,allof,xy,LAYER
M=1000000
def vec(p):return (p.x,p.y)
def padid(p):return p.GetParentFootprint().GetReference()+'.'+p.GetNumber()
def pos(p):
    u=p.GetPosition()
    return tuple(round(i/M,6) for i in vec(u))
def gap(a,b):
    return math.hypot(*[max(0,abs(a[d]-b[d])-(a[s]+b[s])/2) for d,s in [('x','w'),('y','h')]])
def dist(p,q):return math.dist(pos(p),pos(q))
def angle(a):return round(a%360,5)%360
def load(path):return json.loads(Path(path).read_text())
def sho(x):return round(x,6)
def h(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def padmap(board):return {p.m_Uuid.AsString():p for fp in board.GetFootprints() for p in fp.Pads()}
def footprintmap(board):return {f.GetReference():f for f in board.GetFootprints()}
def properties(p):
    return (p.GetNumber(),p.GetNetname(),p.GetAttribute(),p.GetFrontShape(),vec(p.GetSize()),
        p.GetDrillShape(),vec(p.GetDrillSize()),p.GetLayerSet().FmtHex(),p.GetRoundRectRadiusRatio(),
        p.GetFPRelativePosition().x,p.GetFPRelativePosition().y,
        angle(p.GetOrientationDegrees()-p.GetParentFootprint().GetOrientationDegrees()))
def via_locations(board,vias):
    vp=[]
    for f in board.GetFootprints():
      for p in f.Pads():
        if p.GetDrillSizeX() or not p.GetNetname():continue
        side=k.F_Cu if p.IsOnLayer(k.F_Cu) else k.B_Cu
        poly=p.GetEffectivePolygon(side)
        for v in vias:
           if v.GetNetname()!=p.GetNetname() or dist(p,v)>max(vec(p.GetSize()))/M+.7:continue
           q=v.GetPosition()
           if not poly.Contains(q,-1,int(v.GetWidth(k.F_Cu)/2)):continue
           vp.append(dict(location=pos(v),pin=padid(p),net=p.GetNetname(),center=poly.Contains(q),
                  drill_overlap=poly.Contains(q,-1,int(v.GetDrillValue()/2)),layer=board.GetLayerName(side)))
    return vp
def audit(src='tscircuit.json',file='out/c1.kicad_pcb'):
    data=load(src)
    template='hardware/c1/c1.kicad_pcb'
    b=k.LoadBoard(file)
    original=k.LoadBoard(template)
    d=load('design.json')
    unplaced=padmap(original)
    pads=padmap(b)
    fp=footprintmap(b)
    sourcefp=footprintmap(original)
    comp={f['ref']:f for f in data['components']}
    assert fp.keys()==sourcefp.keys()==comp.keys()
    assert len(fp)==78 and b.GetCopperLayerCount()==6
    assert b.GetDesignSettings().GetBoardThickness()==1600000
    assert h('hardware/c1/c1.kicad_pro')==h('out/c1.kicad_pro')
    assert unplaced.keys()==pads.keys()
    assert sum(len(f.Pads()) for f in b.GetFootprints())==len(pads)
    nc=0
    for ref,f in fp.items():
       c=comp[ref]
       assert f.GetLayer()==k.F_Cu and f.GetFPIDAsString()==sourcefp[ref].GetFPIDAsString()
       assert f.m_Uuid.AsString()==sourcefp[ref].m_Uuid.AsString() and pos(f)==xy(c['center'])
       assert angle(f.GetOrientationDegrees())==angle(c['rotation'])
       for p in c['pads']:
          a=pads[p['uuid']]
          base=unplaced[p['uuid']]
          assert properties(a)==properties(base),(ref,p['id'],properties(a),properties(base))
          assert math.dist(pos(a),xy(p))<.000002 and angle(a.GetOrientationDegrees())==angle(p['rotation'])
          assert a.GetNetname()==p['net'] and a.GetNumber()==p['n']
          nc+=bool(p['layers'])
    # Full template pad records cover mask windows, custom polygons and primitives too.
    srcsexp=loads(Path(template).read_text())
    outsexp=loads(Path(file).read_text())
    def adm(pcb):
      out={}
      for f in allof(pcb,'footprint'):
         for p in allof(f,'pad'):
            a=get(p,'at')
            a[3:]=[]
            out[get(p,'uuid')[1]]=p
      return out
    u,v=adm(srcsexp),adm(outsexp)
    diff=[p for p in u if u[p]!=v[p]]
    if diff:
      print('normalized pad change',len(diff),dumps(u[diff[0]])[:360],dumps(v[diff[0]])[:360])
    assert not diff
    assert get(get(srcsexp,'setup'),'stackup')==get(get(outsexp,'setup'),'stackup')
    edge=[p for p in b.GetDrawings() if p.GetLayer()==k.Edge_Cuts]
    assert len(edge)==1
    dims=[abs(x-y)/M for x,y in zip(vec(edge[0].GetStart()),vec(edge[0].GetEnd()))]
    assert dims==[33,31] and pos(fp['J20'])==(100.,100.)
    holes=[p for p in comp['J20']['pads'] if p['drill']]
    assert len(holes)==56
    for ax,side in [('x',16.5),('y',15.5)]:
      for sign in [1,-1]:
       axes=sorted(p['y' if ax=='x' else 'x'] for p in holes if p[ax]==side*sign)
       assert len(axes)==14 and all(abs(v-u-1.27)<1e-6 for u,v in zip(axes,axes[1:]))
    courts=[(ref,f['court']) for ref,f in comp.items() if f.get('court')]
    keep=min((gap(court,p['bb']),ref,p['n']) for ref,court in courts for p in holes)
    copper=min((gap(q['bb'],p['bb']),q['id'],p['n']) for ref,f in comp.items() if ref!='J20' for q in f['pads'] if q['layers'] for p in holes)
    assert keep[0]>=.5 and copper[0]>=.5
    b.BuildConnectivity()
    netset={p.GetNetname() for p in pads.values() if p.GetNetname()}
    vias=[p for p in b.GetTracks() if p.Type()==k.PCB_VIA_T]
    tracks=[p for p in b.GetTracks() if p.Type()!=k.PCB_VIA_T]
    via_sizes=Counter(f'{q.GetWidth(k.F_Cu)/M:g}/{q.GetDrillValue()/M:g}' for q in vias)
    assert all(v.TopLayer()==k.F_Cu and v.BottomLayer()==k.B_Cu for v in vias)
    assert all(v.GetWidth(k.F_Cu)>=300000 and v.GetDrillValue()>=150000 for v in vias)
    assert all(p.GetWidth()>=100000 for p in tracks)
    cals=defaultdict(float)
    netlength=defaultdict(float)
    for t in tracks:
       cals[b.GetLayerName(t.GetLayer())]+=t.GetLength()/M
       netlength[t.GetNetname().split('/')[-1]]+=t.GetLength()/M
    total=sho(sum(cals.values()))
    assert len(vias)==data['stats']['vias'] and len(tracks)==data['stats']['segments'] and abs(total-data['stats']['length'])<.000002
    classes={name:rule for name,rule in d['netclasses'].items() if rule=='RF50'}
    rf={}
    fills={}
    for z in b.Zones():
       layer=z.GetLayer()
       ps=z.GetFilledPolysList(layer)
       fills[b.GetLayerName(layer)]={'net':z.GetNetname(),'polygons':ps.OutlineCount(),'area_mm2':round(sum(ps.Outline(i).Area() for i in range(ps.OutlineCount()))/M**2,3)}
    zref=next(z for z in b.Zones() if z.GetLayer()==k.In1_Cu and z.GetNetname()=='GND')
    ground=zref.GetFilledPolysList(k.In1_Cu)
    for name in classes:
       lines=[t for t in tracks if t.GetNetname()==name]
       nv=sum(v.GetNetname()==name for v in vias)
       assert lines and not nv and all(t.GetWidth()==199000 and t.GetLayer()==k.F_Cu for t in lines)
       samples=good=0
       for t in lines:
          x,y=vec(t.GetStart())
          u,v=vec(t.GetEnd())
          s=math.hypot(u-x,v-y)
          segs=math.ceil(s/20000)
          for i in range(segs+1):
             for off in [-99500,-49750,0,49750,99500]:
                p=k.VECTOR2I(round(x+(u-x)*i/segs-(v-y)*off/s),round(y+(v-y)*i/segs+(u-x)*off/s))
                good+=ground.Contains(p)
                samples+=1
       routes=[t for t in data['traces'] if t['connection_name']==name]
       main=[t for t in routes if not any(s.startswith('C') for s in t['sourceJob']['ids'])]
       paths=sum(math.hypot(q['x']-p['x'],q['y']-p['y']) for t in main for p,q in zip(t['route'],t['route'][1:]))
       rf[name.split('/')[-1]]=dict(total_mm=sho(sum(t.GetLength()/M for t in lines)),main_mm=sho(paths),vias=nv,width_mm=.199,layer='F.Cu',clearance_mm=d['classes']['RF50']['clearance'],reference_samples=samples,reference_hits=good)
    mapped={}
    bynet=defaultdict(list)
    for p in pads.values():
       if p.GetNetname() and p.GetParentFootprint().GetReference().startswith('U'):bynet[p.GetNetname()].append(p)
    for p in pads.values():
       ref=p.GetParentFootprint().GetReference()
       if ref.startswith('C') and p.GetNumber()=='1' and bynet[p.GetNetname()]:
          u=min(bynet[p.GetNetname()],key=lambda q:dist(p,q))
          mapped[ref]=dict(net=p.GetNetname(),nearest=padid(u),mm=sho(dist(p,u)))
    filtercaps={k:v for k,v in mapped.items() if v['net'].split('/')[-1] in {'VIN','VDD_HOST_1V8','HOST_DECD','HOST_DECA','MODEM_IO_1V8','SIM1_VOUT'}}
    intended=load('code/bypass.json')
    keyed={padid(p):p for p in pads.values()}
    assert set(intended)==set(filtercaps)
    for ref,pp in intended.items():
       p=keyed[ref+'.1']
       targets=[keyed[u] for u in pp.split(' ')]
       assert all(p.GetNetname()==x.GetNetname() for x in targets)
       u=min(targets,key=lambda t:dist(p,t))
       filtercaps[ref].update(target=padid(u),target_mm=sho(dist(p,u)))
    vip=via_locations(b,vias)
    metrics=dict(footprints=len(fp),top=len(fp),bottom=0,all_pad_records=len(pads),electrical_pads=nc,verified_pad_records=len(pads),named_nets=len(netset),
       dimensions_mm=dims,thickness_mm=1.6,layers=6,area_mm2=1023,stackup_matches=True,project_matches=True,castellations=len(holes),edge_pitch_mm=1.27,bottom_lands=len(comp['J20']['pads'])-len(holes),
       min_courtyard_gap_mm=sho(keep[0]),nearest_courtyard=keep[1:],min_copper_pad_gap_mm=sho(copper[0]),nearest_pad=copper[1:],
       segments=len(tracks),track_length_mm=total,layer_length_mm={l:sho(v) for l,v in cals.items()},min_trace_mm=min(p.GetWidth() for p in tracks)/M,via_count=len(vias),via_sizes_mm=via_sizes,
       pad_center_hits=sum(v['center'] for v in vip),drill_hits=sum(v['drill_overlap'] for v in vip),land_overlaps=len(vip),vip=vip,rf=rf,
       rf_main_sum_mm=sho(sum(s['main_mm'] for s in rf.values())),rf_all_mm=sho(sum(s['total_mm'] for s in rf.values())),
       rf_reference_full=all(q['reference_hits']==q['reference_samples'] for q in rf.values()),
       nets_mm={x:sho(y) for x,y in sorted(netlength.items())},zones=fills,decoupling=filtercaps,
       decoupling_count=len(filtercaps),decoupling_target_median_mm=sho(statistics.median(v['target_mm'] for v in filtercaps.values())),
       nearest_ic_median_mm=sho(statistics.median(v['mm'] for v in filtercaps.values())),all_cap_ic_median_mm=sho(statistics.median(v['mm'] for v in mapped.values())),
       unrouted=b.GetConnectivity().GetUnconnectedCount(False),solver_jobs=Counter(t['solver'] for t in data['traces']))
    for key in ['vip','rf','nets_mm','decoupling','zones']:print(key,metrics[key] if key in ['rf','zones'] else len(metrics[key]))
    print({k:v for k,v in metrics.items() if k not in ['vip','rf','nets_mm','decoupling','zones']})
    return metrics
if __name__=='__main__':
    data=audit(*sys.argv[1:3])
    Path(sys.argv[3] if len(sys.argv)>3 else 'metrics.json').write_text(json.dumps(data,indent=2)+'\n')
