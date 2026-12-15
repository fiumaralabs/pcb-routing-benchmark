"""Geometry and identity audit for the KiCad 10 board, X2 paste plot and exported pick positions."""
from collections import Counter, defaultdict
from pathlib import Path
import math, json, csv, re, statistics, hashlib, itertools
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union
from review import geom

def get(f):return json.loads(Path(f).read_text())
def table(f):return list(csv.DictReader(open(f)))
def export_csv(name,rows):
 with open('review/'+name+'.csv','w',newline='') as fp:
  dest=csv.DictWriter(fp,fieldnames=rows[0].keys());dest.writeheader();dest.writerows(rows)
s=get('tmp/final-geometry.json')
d=s['data'];names=s['layers'];tr=s['traces']
boms=table('out/c1-bom.csv');places=table('review/placement.csv')
assert set(d)==set(r['Reference'] for r in boms)==set(r['Ref'] for r in places)
assert len(boms)==len(places)==len(d)==78
for r in places:
 ref=r['Ref'];fp=s['bom'][ref]
 x,y,a=d[ref]['pos']
 assert r['Side']=='top' and (r['Val'],r['Package'])==(fp['value'],fp['footprint'].split(':')[-1])
 assert abs(float(r['PosX'])-100-x)<1e-6 and abs(-float(r['PosY'])-80-y)<1e-6 and float(r['Rot'])%360==a%360

paste=Path('tmp/checkplots/c1-F_Paste.gbr').read_text()
assert '%FSLAX46Y46*%' in paste
plotted=defaultdict(list)
for ref,body in re.findall(r'%TO.C,(.*?)\*%(.*?)%TD\*%',paste,re.S):
 for x,y in re.findall(r'X(\d+)Y-(\d+)D03\*',body):
  plotted[ref].append((round(int(x)/1e6-100,6),round(int(y)/1e6-80,6)))
assert set(plotted)==set(d)-{'J20'}
for ref,apertures in s['paste'].items():
 assert sorted(plotted[ref])==sorted((x,y) for x,y,w,h in apertures), (ref,plotted[ref],apertures)
for ref in ['C23','C24','C25','C26','C27','C28','C29','C31','C32','C33','C34','C35']:
 assert len(plotted[ref])==2
 assert all(any(geom(p).contains(Point(pt)) for p in d[ref]['pads']) for pt in plotted[ref])
rows=[]
for r in boms:
 ref=r['Reference'];fp=s['bom'][ref]
 assert (r['Value'],r['Footprint'],bool(r['DNP']))==(fp['value'],fp['footprint'],fp['dnp'])
 state='carrier copper' if ref=='J20' else 'DNP' if fp['dnp'] else 'fitted'
 rows.append(dict(reference=ref,quantity=1,state=state,value=fp['value'],footprint=fp['footprint'],board_and_placement='match',paste_flashes=len(plotted[ref]),mpn=r['MPN'] or ('n/a' if ref=='J20' else 'missing'),manufacturer='n/a' if ref=='J20' else 'missing',supply='not checked'))
export_csv('correlation',rows)
dnp=sorted(r for r in d if s['bom'][r]['dnp'])
print('BOM states and missing MPNs',Counter((r['state'],r['mpn']=='missing') for r in rows),'paste flashes',sum(map(len,plotted.values())))
print('DNP',dnp)
assert len(dnp)==13
# Pin order is checked against the human-readable pin map as well as against the input PCB.
pinmap={int(n):sig for n,sig in re.findall(r'^\| (\d+) \| (\S+) \|',Path('docs/c1/pin-map.md').read_text(),re.M)}
allpads=[p for f in d.values() for p in f['pads']]
contact={int(p[0].split('.')[1]):p for p in allpads if p[7]=='A'}
assert len(contact)==56 and set(pinmap)==set(contact)
assert len([p for p in allpads if p[7]=='B'])==6
assert all(p[0].startswith('J20.') and p[1]=='GND' for p in allpads if p[7]=='B')
assert all(p[0].startswith('J20.') for p in contact.values())
carrier=[]
for i in range(1,57):
 _,n,x,y,w,h,*_=contact[i]
 side=(i-1)//14
 assert pinmap[i]==('NC' if n.startswith('unconnected-') else n)
 assert [x==0,y==31,x==33,y==0][side] and ((w,h)==(2,1) if side in [0,2] else (w,h)==(1,2))
 if (i-1)%14:
  px,py=contact[i-1][2:4]
  assert (round(x-px,4),round(y-py,4))==[(0,1.27),(1.27,0),(0,-1.27),(-1.27,0)][side]
 carrier.append(dict(pin=i,net=pinmap[i],x_mm=x,y_mm=y,side=['left','bottom','right','top'][side]))
export_csv('carrier',carrier)
margin=min((round(min(x,y,33-X,31-Y)-1,6),ref) for ref,f in d.items() if ref!='J20' for x,y,X,Y in [f['court']])
assert margin[0]>=.5
print('Margin',margin)
shapes=[(p,geom(p)) for p in allpads]
vias=[(n,w,*p[0]) for n,l,w,p in tr if l=='v']
vip=[];outside=[]
for n,w,x,y in vias:
 center=Point(x,y)
 closest=min((sh.distance(center)-(.05 if pad[0].startswith('U3.') else 0),pad[0]) for pad,sh in shapes)
 if closest[0]<w/2:
  assert closest[1]=='U5.49' and [x,y] in s['vip'] and n=='GND'
  vip.append([x,y])
 else:
  outside.append((round(closest[0]-w/4,6),closest[1],x,y))
assert sorted(vip)==s['vip']
print('Filled locations',sorted(vip),'closest ordinary drill-to-land clearance incl modem mask', min(outside))
export_csv('fill-and-cap',[dict(reference='U5.49',net='GND',x_from_left_mm=x,y_from_top_mm=y,board_x_mm=round(100+x,6),board_y_mm=round(80+y,6),land_mm=.30,drill_mm=.15,filled='yes',capped='yes') for x,y in sorted(vip)])
layerlength=Counter();lengths=Counter();layers=defaultdict(set);widths=defaultdict(set);ts=defaultdict(list);nv=Counter()
for n,l,w,p in tr:
 if l=='v':
  nv[n]+=1;continue
 seg=LineString(p)
 lengths[n]+=seg.length;layerlength[names[l]]+=seg.length
 layers[n].add(names[l]);widths[n].add(w);ts[n].append((seg,l,w))
assert set(layerlength)=={'F.Cu','In3.Cu','In4.Cu'} and abs(sum(lengths.values())-s['api_length'])<1e-6
print('Widths',sorted(set(v for w in widths.values() for v in w)))
print('Lengths',layerlength,'tracks',len(tr)-len(vias),'vias',len(vias))
station={}
for layer in names:
 for net in ['GND','VIN','VDD_HOST_1V8']:
  polys=[Polygon(p).buffer(0) for n,l,p in get('tmp/poly.json') if n==net and l==layer]
  station[layer,net]=unary_union(polys)
ground=[station[l,'GND'] for l in names]
# Preserve isolated C40/C41 returns around the matching ladder.
pad={p[0]:p for p in allpads if p[7]=='F'}
assert all(geom(pad[ref]).distance(ground[0])>.14 for ref in ['U5.32','C40.2','C41.2'])
c41via=Point(26.13,7.30)
assert ('GND',.3,26.13,7.3) in vias
assert all(station[l,n].distance(c41via)>.15 for l in names[:-1] for n in ['GND','VIN','VDD_HOST_1V8'] if not station[l,n].is_empty)
assert ground[-1].covers(c41via)
assert all(ground[0].intersects(sh) for pp,sh in shapes if pp[0] in ('J10.2','J1.2','J2.2'))
rf=[];proj=get('out/c1.kicad_pro')
rfclass=next(c for c in proj['net_settings']['classes'] if c['name']=='RF50')
assert rfclass['track_width']==.199 and rfclass['clearance']==.15
for spec in proj['net_settings']['netclass_patterns']:
 if spec['netclass']!='RF50':continue
 n=spec['pattern'].split('/')[-1]
 assert spec['pattern'] in s['nets']
 assert nv[n]==0 and layers[n]=={'F.Cu'} and widths[n]=={.199}
 ref=all(ground[1].covers(line.buffer(w/2,quad_segs=32)) for line,l,w in ts[n])
 gap=min(line.distance(ground[0])-w/2 for line,l,w in ts[n])
 assert ref and gap>.1499,(n,ref,gap)
 rf.append(dict(net=n,layer='F.Cu',width_mm=.199,length_mm=round(lengths[n],5),vias=nv[n],in1_covers_full_track=ref,minimum_top_pour_distance_mm=round(gap,5)))
assert len(rf)==6
export_csv('rf',rf)
print('RF',[(x['net'],x['length_mm'],x['minimum_top_pour_distance_mm']) for x in rf])
usb={}
for n in ('MODEM_USB_DP','MODEM_USB_DN'):
 assert nv[n]==1 and layers[n]=={'F.Cu','In4.Cu'}
 usb[n]=round(lengths[n],6)
assert abs(usb['MODEM_USB_DP']-usb['MODEM_USB_DN'])<.00001
print('USB',usb)
# Distances are straight line distances between pad centres, not electrical path lengths.
targets={1:'U3.42',2:'U3.42',3:'U3.43',4:'U3.42',5:'U3.42',6:'U3.43',7:'U3.43',8:'U1.2',9:'U1.6',22:'U3.24',26:'U3.14',30:'U5.36',31:'U5.10',32:'U5.22',33:'U5.48',34:'U5.36',35:'U5.45',36:'U5.43',37:'U5.43',39:'U5.33',43:'U8.8',80:'U10.J4',81:'U10.B1'}
dec=[]
for c,ic in targets.items():
 ref='C%d'%c
 cap=pad[ref+'.1'];v=pad[ic]
 assert cap[1]==v[1]
 dist=math.dist(cap[2:4],v[2:4])
 nearest,nearref=min((math.dist(cap[2:4],p[2:4]),k) for k,p in pad.items() if k.split('.')[0]==ic.split('.')[0] and p[1]==cap[1])
 dec.append(dict(cap=ref,pin=ic,rail=cap[1],dist_mm=round(dist,5),nearest_same_rail_pin=nearref,nearest_mm=round(nearest,5),base=ref not in dnp))
med=statistics.median(c['dist_mm'] for c in dec)
mednearest=statistics.median(c['nearest_mm'] for c in dec)
export_csv('decoupling',dec)
print('Decoupling medians',med,mednearest,'max',max(z['dist_mm'] for z in dec))
print('All',[(x['cap'],round(x['dist_mm'],3)) for x in dec])
export_csv('nets',[dict(net=n,length_mm=round(lengths[n],6),vias=nv[n],track_layers=', '.join(sorted(layers[n])),widths_mm=', '.join(str(v) for v in sorted(widths[n]))) for n in sorted(set(lengths)|set(nv))])
dr=get('drc.json')
for rep in [dr,get('logs/drc-refilled.json')]:
 assert not any(rep[k] for k in ['violations','unconnected_items','schematic_parity'])
assert proj['board']['design_settings']['drc_exclusions']==[]
a=dict(footprints=len(d),named_nets=len(s['nets']),numbered_pads=len(allpads),min_edge_margin_mm=margin[0],limiting_courtyard=margin[1],track_segments=len(tr)-len(vias),track_length_mm=round(s['api_length'],6),track_lengths_by_layer_mm={k:round(v,6) for k,v in sorted(layerlength.items())},min_track_mm=min(w for n,l,w,p in tr if l!='v'),vias=len(vias),vias_by_function=dict(GND=nv['GND'],VIN=nv['VIN'],VDD_HOST_1V8=nv['VDD_HOST_1V8'],signal=len(vias)-nv['GND']-nv['VIN']-nv['VDD_HOST_1V8']),via_sizes_mm=s['drills'],via_in_pad_filled_capped=len(vip),vip_positions_mm=sorted(vip),filled_copper_zones=sum(not z['rule'] for z in s['zones']),rule_areas=sum(z['rule'] for z in s['zones']),antenna_nets=rf,rf_total_mm=round(sum(x['length_mm'] for x in rf),6),usb_track_lengths_mm=usb,decoupling_count=len(dec),decoupling_median_mm=med,nearest_same_ic_median_mm=mednearest,base_decoupling_median_mm=statistics.median(t['dist_mm'] for t in dec if t['base']),dnp=dnp,paste_flashes=sum(map(len,plotted.values())),board_sha256=hashlib.sha256(Path('out/c1.kicad_pcb').read_bytes()).hexdigest())
Path('review/geometry.json').write_text(json.dumps(a,indent=2)+'\n')
