"""Translate native tscircuit placement, trace, via and copper pour results onto the KiCad project.

Coordinates are Cartesian in tscircuit. KiCad uses a page-space origin and downward Y.
Original footprints are copied as complete records to preserve apertures, lands and metadata.
"""
import json,re,math,uuid,sys
from pathlib import Path
src=Path('input/hardware/c1/c1.kicad_pcb').read_text()
footprints={}
for m in re.finditer(r'^\t\(footprint .*?^\t\)\n',src,re.S|re.M):
    name=re.search(r'\(property "Reference" "(.*?)"',m[0])[1]
    footprints[name]=m[0]
assert len(footprints)==78
base=src[:src.index('\t(footprint ')]
end=src[src.rfind('\n\t)\n',0,src.rfind('\n)'))+4:]
tail=src.split(list(footprints.values())[-1])[1].rstrip()[:-1]
layers=dict(top='F.Cu',inner1='In1.Cu',inner2='In2.Cu',inner3='In3.Cu',inner4='In4.Cu',bottom='B.Cu')
def read(path):
    return json.loads(Path(path).read_text())
def number(v):
    return ('%.6f'%v).rstrip('0').rstrip('.') if abs(v)>0.00000049 else '0'
def pos(p):
    return number(150+p['x'])+' '+number(100-p['y'])
def uid(s):
    return str(uuid.uuid5(uuid.NAMESPACE_URL,'tscircuit/c1/'+s))
def part(c,hide):
    ref=c['componentId']
    angle=c['ccwRotationOffset']
    rec=footprints[ref]
    # KiCad 10 footprint rule polygons are in board coordinates, unlike pad offsets.
    if '(keepout' in rec:
        old=re.search(r'\(at ([\d. -]+)\)',rec)[1].split()
        cos=round(math.cos(math.radians(angle)))
        sin=round(math.sin(math.radians(angle)))
        def world(m):
            x=float(m[1])-float(old[0])
            y=float(old[1])-float(m[2])
            point={'x':c['center']['x']+cos*x-sin*y,'y':c['center']['y']+sin*x+cos*y}
            return '(xy '+pos(point)+')'
        rec=re.sub(r'\(xy ([.\d-]+) ([.\d-]+)\)',world,rec)
    if hide is True or (hide and ref in hide):
        rec=re.sub(r'(\(property "Reference" .*?\n\s*\(layer "F.SilkS"\)\n)(?!\s*\(hide yes\))',r'\1\t\t\t(hide yes)\n',rec,count=1,flags=re.S)
        rec=rec.replace('(hide yes)\n\t\t\t(hide yes)','(hide yes)')
    def at(m):
        a=m[1].split()
        rot=(float(a[2]) if len(a)>2 else 0)+angle
        rot=(rot+180)%360-180
        return '(at '+a[0]+' '+a[1]+' '+number(rot)+')'
    rec=re.sub(r'\(at ([\d. -]+)\)',at,rec)
    rec=re.sub(r'\(at [\d. -]+\)','(at '+pos(c['center'])+' '+number((angle+180)%360-180)+')',rec,count=1)
    return rec
def outline(b):
    ans=''
    for i,p in enumerate(b['outline']):
        q=b['outline'][i-1]
        ans+='\t(gr_line (start '+pos(q)+') (end '+pos(p)+') (stroke (width 0.05) (type default)) (layer "Edge.Cuts") (uuid "'+uid('edge'+str(i))+'"))\n'
    return ans
def trace(t,i):
    out=[]
    prev=None
    for j,item in enumerate(t['route']):
        net=json.dumps(t['connection_name'])
        suffix=' (net '+net+') (uuid "'+uid(f'trace-{i}-{j}')+'"))\n'
        if item['route_type']=='via':
            out.append('\t(via (at '+pos(item)+') (size '+number(t['viaDiameter'])+') (drill '+number(t['viaDrill'])+') (layers "F.Cu" "B.Cu")'+suffix)
            prev=None
            continue
        assert item['route_type']=='wire'
        if prev is not None:
            assert item['layer']==prev['layer'] and item['width']==prev['width']
            if pos(prev)!=pos(item):
                out.append('\t(segment (start '+pos(prev)+') (end '+pos(item)+') (width '+number(item['width'])+') (layer "'+layers[item['layer']]+'")'+suffix)
        prev=item
    return ''.join(out)
def zone(region,i):
    pts=' '.join('(xy '+pos(p)+')' for p in region['outline'])
    assert region['padMargin']==region['traceMargin'] and not region['use_thermal_reliefs']
    return f"""\t(zone (net "{region['connectivityKey']}") (layer "{layers[region['layer']]}") (uuid "{uid('region'+str(i))}")
        (hatch edge 0.5) (connect_pads yes (clearance {number(region['traceMargin'])}))
        (min_thickness {number(region['minThickness'])})
        (fill yes (thermal_gap 0.3) (thermal_bridge_width 0.3))
        (polygon (pts {pts})))\n"""
def records(data,hide=None):
    if hide is None:hide=data.get('hide',[])
    return (base+outline(data['board']),[part(c,hide) for c in data['prefix']],
            [trace(t,i) for i,t in enumerate(data.get('traces',[]))],
            [zone(z,i) for i,z in enumerate(data.get('regions',[]))],tail+')\n')
def convert(data,path='out/c1.kicad_pcb',hide=None):
    a,b,c,d,e=records(data,hide)
    Path(path).write_text(a+''.join(b+c+d)+e)
if __name__=='__main__':
    data=read(sys.argv[1])
    convert(data,sys.argv[2] if len(sys.argv)>2 else 'out/c1.kicad_pcb')
