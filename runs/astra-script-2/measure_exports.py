"""Cross-check released-for-review exports against KiCad geometry and population."""
from measure_board import *
from xml.etree import ElementTree
from collections import Counter
import struct
def rows(file,key):
    with (output/file).open(newline='') as f:
        data=list(csv.DictReader(f))
        result={r[key]:r for r in data}
        assert len(data)==len(result)==len(fp)
        assert set(result)==set(fp)
        return result
bom=rows('c1-bom.csv','Reference')
positions=rows('positions.csv','Ref')
fab=output/'fab-review'
dnp=[]
report=json.loads((review/'report.json').read_text())
assert len(report['bom']['lines'])==len(bom)
for line in report['bom']['lines']:
    assert line['quantity']==1 and len(line['references'])==1
    r=line['references'][0]
    assert line['value']==bom[r]['Value'] and line['footprint']==bom[r]['Footprint']
    assert (line['mpn'] or '')==bom[r]['MPN'],r
    assert all(line[field]['status']=='not-checked' for field in ('sourceability','lifecycle','pricing','alternatives'))
# Check both side stencil flash coordinates, retaining unnumbered KiCad paste-only pads.
paste={}
for side,layer in [('F',k.F_Paste),('B',k.B_Paste)]:
    flashes=Counter()
    for line in (fab/f'c1-{side}_Paste.gbr').read_text().splitlines():
        if line.startswith('%TO.C,'):ref=line[6:].split('*')[0]
        if line.endswith('D03*'):
            m=re.fullmatch(r'X(-?\d+)Y(-?\d+)D03\*',line)
            assert m,line
            flashes[(ref,int(m[1]),-int(m[2]))]+=1
    expected=Counter((r,*xy(p)) for r,f in fp.items() for p in f.Pads() if p.IsOnLayer(layer))
    print(side,'paste',sum(flashes.values()),sum(expected.values()),'actual-only',list((flashes-expected).items())[:3],'expected-only',list((expected-flashes).items())[:3])
    assert flashes==expected
    paste[side]=Counter()
    for (r,x,y),qty in flashes.items():paste[side][r]+=qty
assert set(paste['F'])==set(fp)-{'J20'} and paste['B']=={'J20':6}
census=[]
for r,row in bom.items():
    f,pos=fp[r],positions[r]
    assert row['Value']==pos['Val']==f.GetValue(),(r,row['Value'],pos['Val'],f.GetValue())
    assert row['Footprint']==f.GetFPIDAsString() and row['Footprint'].split(':')[-1]==pos['Package']
    assert pos['Side']=='top' and (float(pos['Rot'])-f.GetOrientationDegrees())%360==0
    assert xy(f)==(round(float(pos['PosX'])*nm),-round(float(pos['PosY'])*nm))
    assert f.IsDNP()==(row['DNP']=='DNP')
    if f.IsDNP():dnp.append(r)
    census.append(dict(reference=r,qty=1,population='carrier copper' if r=='J20' else 'DNP' if f.IsDNP() else 'fit',
        value=row['Value'],footprint=row['Footprint'],mpn=row['MPN'] or ('n/a' if r=='J20' else 'unspecified'),
        manufacturer='unspecified',supply='not checked',origin_and_rotation_match=True,top_paste_flashes=paste['F'][r],bottom_paste_flashes=paste['B'][r]))
with (review/'component-check.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=census[0].keys());w.writeheader();w.writerows(census)
print('Rows',len(census),'DNP',dnp,'missing MPN',sum(not b['MPN'] for b in bom.values()))
size_table={}
hits=[]
for line in (fab/'c1-PTH.drl').read_text().splitlines():
    if m:=re.fullmatch(r'(T\d+)C([.\d]+)',line):size_table[m[1]]=round(nm*float(m[2]))
    if re.fullmatch('T[0-9]+',line):diam=size_table[line]
    if line.startswith('X'):
        m=re.fullmatch(r'X([-0-9.]+)Y([-0-9.]+)',line)
        assert m,line
        hits.append((diam,round(nm*float(m[1])),-round(nm*float(m[2]))))
expected_drills=[(v.GetDrillValue(),*xy(v)) for v in vias]+[(p.GetDrillSize().x,*xy(p)) for p in pins.values()]
assert Counter(expected_drills)==Counter(hits),(list((Counter(expected_drills)-Counter(hits)).elements())[:5],list((Counter(hits)-Counter(expected_drills)).elements())[:5])
assert not [p for f in fp.values() for p in f.Pads() if p.GetDrillSize().x and p.GetAttribute()==k.PAD_ATTRIB_NPTH]
if (root/'work/empty-NPTH.drl').exists():
    assert not re.search(r'^(T\d+|X\d+)',(root/'work/empty-NPTH.drl').read_text(),flags=re.M)
print('PTH',Counter(d for d,x,y in hits))
contour=set()
for line in (fab/'c1-Edge_Cuts.gbr').read_text().splitlines():
    if m:=re.fullmatch('X(-?\\d+)Y(-?\\d+)D0([12])\\*',line):
        p=(int(m[1]),-int(m[2]))
        if m[3]=='1':contour.add(frozenset((prev,p)))
        prev=p
assert contour==lines
gerbers=list(fab.glob('*.gbr'))
assert len(gerbers)==13 and all(g.read_text().strip().endswith('M02*') for g in gerbers)
checks=dict(matching_bom_and_position_rows=len(census),dnp=dnp,base_fitted_excluding_copper=len(fp)-1-len(dnp),bom_missing_mpn=sum(not b['MPN'] for b in bom.values()),
  base_parts_missing_mpn=sum((not b['MPN']) and not b['DNP'] and r!='J20' for r,b in bom.items()),placement_deltas=0,gerbers=len(gerbers),outline_gerber_matches=True,
  top_paste_flashes=sum(paste['F'].values()),bottom_paste_flashes=sum(paste['B'].values()),paste_flash_position_deltas=0,
  plated_holes=len(hits),plated_holes_by_diameter_mm={str(mm(d)):n for d,n in sorted(Counter(d for d,x,y in hits).items())},nonplated_holes=0,plated_hole_deltas=0)
log=[json.loads(line) for line in (root/'frames/log.jsonl').read_text().splitlines()]
names=sorted((root/'frames').glob('*.svg'))
assert len(names)==len(log)
for i,(row,path) in enumerate(zip(log,names),1):
    assert i==row['frame'] and path.stem==f'{i:04}'
    assert set(['frame','t','step','phase','placed','vias','unrouted'])<=row.keys()
    assert row['phase'] in ['place','route','pour'] and row['step']
    if i>1:assert row['t']>=log[i-2]['t']
    assert ElementTree.parse(path).getroot().tag.endswith('svg')
assert log[-1]['vias']==len(vias) and log[-1]['placed']==len(fp) and log[-1]['unrouted']==0
recording={'frames':len(log),'by_phase':dict(Counter(r['phase'] for r in log)),'last_frame_s':log[-1]['t'],'reconstructed':any(r.get('reconstructed',False) for r in log)}
images={p:struct.unpack('>II',(root/p).read_bytes()[16:24]) for p in ('combined.png','top3d.png','review/filled-combined.png')}
print(checks,recording,images)
(review/'export-checks.json').write_text(json.dumps(dict(checks=checks,recording=recording,images=images),indent=2)+'\n')
