"""Lossless KiCad footprint adapters for tscircuit. Compute all offsets in y-up mm."""
import pcbnew as k, json, collections, os
from pathlib import Path
from sexpdata import loads, dumps
src = Path('hardware/c1/c1.kicad_pcb')
def parts(tree, key):
    return [s for s in tree if type(s)==list and str(s[0])==key]
def one(tree,key):
    return next(iter(parts(tree,key)),None)
def xy(v, origin):
    return {'x':(v.x-origin.x)/1e6,'y':(origin.y-v.y)/1e6}
def box(b, o):
    return dict(**xy(b.GetCenter(),o),w=b.GetWidth()/1e6,h=b.GetHeight()/1e6)
def rbox(items, o):
    items=list(items)
    if not items: return None
    b=items[0].GetBoundingBox()
    for item in items[1:]: b.Merge(item.GetBoundingBox())
    return box(b,o)
def extract():
    board=k.LoadBoard(str(src))
    source=loads(src.read_text())
    fps={one(x,'property')[2]:x for x in parts(source,'footprint')}
    components={}
    for fp in sorted(board.GetFootprints(),key=lambda f:f.GetReferenceAsString() if hasattr(f,'GetReferenceAsString') else f.GetReference()):
        ref=fp.GetReference()
        origin=fp.GetPosition()
        assert fp.GetOrientationDegrees()==0 and fp.GetLayer()==k.F_Cu
        graphics=list(fp.GraphicalItems())
        c=components[ref]=dict(ref=ref, footprint=fp.GetFPIDAsString(), value=fp.GetValue(),
          bbox=box(fp.GetBoundingBox(False),origin), uuid=fp.m_Uuid.AsString(),
          court=rbox((el for el in graphics if el.GetLayer()==k.F_CrtYd),origin),
          silk=rbox((el for el in graphics if el.GetLayer()==k.F_SilkS),origin),
          fab=rbox((el for el in graphics if el.GetLayer()==k.F_Fab),origin),
          label=box(fp.Reference().GetBoundingBox(),origin) if fp.Reference().IsVisible() else None,
          pads=[],keepouts=[])
        ss={one(p,'uuid')[1]:p for p in parts(fps[ref],'pad')}
        for i,p in enumerate(fp.Pads()):
            num=p.GetNumber()
            uuid=p.m_Uuid.AsString()
            s=ss[uuid]
            cu=[l for l in ['top','inner1','inner2','inner3','inner4','bottom'] if p.IsOnLayer(dict(top=k.F_Cu,bottom=k.B_Cu,inner1=k.In1_Cu,inner2=k.In2_Cu,inner3=k.In3_Cu,inner4=k.In4_Cu)[l])]
            c['pads'].append(dict(id=f'{ref}.{num}#{i}',ref=ref,n=num,uuid=uuid,net=p.GetNetname(),off=xy(p.GetPosition(),origin),layers=cu,box=box(p.GetBoundingBox(),origin),
                w=p.GetSize().x/1e6,h=p.GetSize().y/1e6,theta=p.GetOrientationDegrees(), drill=p.GetDrillSize().x/1e6,
                shape=str(s[3]),rr=min(p.GetSize().x,p.GetSize().y)/1e6*one(s,'roundrect_rratio')[1] if str(s[3])=='roundrect' else 0,
                kicad=dumps(s)))
        for s in parts(fps[ref],'zone'):
            assert one(s,'keepout')
            c['keepouts'].append([dict(x=round(x-origin.x/1e6,6),y=round(origin.y/1e6-y,6)) for _,x,y in parts(one(one(s,'polygon'),'pts'),'xy')])
    assert len(components)==78
    nets=collections.defaultdict(list)
    for ref, c in components.items():
        for p in c['pads']:
            if p['layers']: nets[p['net']].append(p['id'])
    proj=json.loads(src.with_suffix('.kicad_pro').read_text())
    cfg=proj['net_settings']
    design=dict(components=components,nets=nets,rules=proj['board']['design_settings']['rules'],
        classes={c['name']:c for c in cfg['classes']}, netclasses={n['pattern']:n['netclass'] for n in cfg['netclass_patterns']})
    Path('design.json').write_text(json.dumps(design,indent=1)+'\n')
    print(len(components),'parts',len(nets),'nets',sum(map(len,nets.values())),'electrical pads')
    for n,ids in sorted(nets.items()):
        if len(ids)>1: print(n,' '.join(x.split('#')[0] for x in ids))
    seen=set()
    for r,c in components.items():
        if c['footprint'] not in seen:
            print(r, ' '.join(f"{key}={b['w']:.3f}x{b['h']:.3f}@{b['x']:.3f},{b['y']:.3f}" for key in ['court','bbox','label','silk'] if (b:=c[key])))
            seen.add(c['footprint'])
    print(components['J1']['keepouts'])
if __name__=='__main__': extract()
