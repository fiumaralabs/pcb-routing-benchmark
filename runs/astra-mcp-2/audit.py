"""Measure the saved design. Read-only KiCad access."""
import pcbnew as k,math,json,collections,statistics,sys,re
b=k.LoadBoard('out/c1.kicad_pcb')
def xy(v):return (round(v.x/1e6-100,6),round(v.y/1e6-90,6))
def pt(x,y):return k.VECTOR2I(round((x+100)*1e6),round((y+90)*1e6))
def save(name,data):
 with open('inspect/'+name+'.json','w') as f:json.dump(data,f,indent=2)
def rect(e):
 r=e.GetBoundingBox()
 return [*xy(r.GetPosition()),*xy(r.GetEnd())]
def gap(a,b):
 return math.hypot(max(0,a[0]-b[2],b[0]-a[2]),max(0,a[1]-b[3],b[1]-a[3]))
def levels(f):return b.GetLayerName(f.GetLayer())
gnd={}
planes=[]
for z in b.Zones():
 code=z.GetLayer()
 polys=z.GetFilledPolysList(code)
 planes.append([b.GetLayerName(code),z.GetNetname(),round(polys.Area()/1e12,2),z.IsFilled()])
 if z.GetNetname()=='GND':gnd[b.GetLayerName(code)]=polys
refs={f.GetReference():f for f in b.GetFootprints()}
sides=collections.Counter(levels(f) for f in refs.values())
pads=[];cast=[];inner=[];edgegap=[];pwr=[]
for ref,f in refs.items():
 for p in f.Pads():
  ls=p.GetLayerSet()
  if not p.GetNumber() or not (ls.Contains(k.F_Cu) or ls.Contains(k.B_Cu)):continue
  name=ref+'.'+p.GetNumber()
  if ref=='J20':
   (cast if p.GetDrillSize().x else inner).append((name,rect(p),xy(p.GetPosition()),p.GetNetname()))
  layer=k.F_Cu if ls.Contains(k.F_Cu) else k.B_Cu
  pads.append((name,p.GetNetname(),xy(p.GetPosition()),rect(p),p.GetEffectivePolygon(layer)))
for ref,f in refs.items():
 if ref=='J20':continue
 rr=[rect(t) for t in f.GraphicalItems() if t.GetLayer()==k.F_CrtYd]
 assert rr
 box=[(min if i<2 else max)(q[i] for q in rr) for i in range(4)]
 for n,r,*_ in cast:edgegap.append((round(gap(box,r),4),ref,n))
bylayer=collections.Counter(); bynet=collections.Counter();widths=collections.defaultdict(set)
via=collections.Counter();viasizes=collections.Counter();vip=[];minvia=[];rf={};ntrace=0;orth=[];allvs=[]
rfclass={c['pattern'] for c in json.load(open('out/c1.kicad_pro'))['net_settings']['netclass_patterns'] if c['netclass']=='RF50'}
for name in sorted(rfclass):rf[name]=dict(vias=0,layers=[],widths_mm=[],length_mm=0,In1_checked=0,In1_uncovered=0)
for t in b.GetTracks():
 n=t.GetNetname()
 if t.GetClass()=='PCB_VIA':
  v=t.GetPosition();x,y=xy(v);rad=t.GetFrontWidth()/2e6
  via[n]+=1;viasizes['%g/%g'%(2*rad,t.GetDrillValue()/1e6)]+=1
  if n in rf:rf[n]['vias']+=1
  allvs.append((x,y,n))
  for pad,net,center,r,polys in pads:
   if gap((x,y,x,y),r)>1:continue
   ds=polys.Distance(v)/1e6
   minvia.append((round(ds-rad,5),pad,n,x,y))
   if ds<rad-1e-6:vip.append([pad,n,x,y,round(ds,6)])
  continue
 a=xy(t.GetStart());d=xy(t.GetEnd());l=levels(t);w=t.GetWidth()/1e6
 le=math.dist(a,d)
 if min(abs(a[0]-d[0]),abs(a[1]-d[1]),abs(abs(a[0]-d[0])-abs(a[1]-d[1])))>2e-6:orth.append([n,a,d])
 ntrace+=1;bylayer[l]+=le;bynet[n]+=le;widths[n].add(w)
 if n in rf:
  r=rf[n];r['length_mm']+=le
  if l not in r['layers']:r['layers'].append(l)
  if w not in r['widths_mm']:r['widths_mm'].append(w)
  num=max(1,math.ceil(le/.025))
  for i in range(num+1):
   for off in (-w/2,0,w/2):
    x=a[0]+(d[0]-a[0])*i/num-(d[1]-a[1])*off/le
    y=a[1]+(d[1]-a[1])*i/num+(d[0]-a[0])*off/le
    r['In1_checked']+=1
    if not gnd['In1.Cu'].Contains(pt(x,y)):r['In1_uncovered']+=1
for r in rf.values():r['length_mm']=round(r['length_mm'],5)
for ref,net,c,*_ in pads:
 if ref.startswith('C') and ref.endswith('.1') and ref.split('.')[0] not in {'C40','C41','C42','C44','C45'}:
  pairs=[(math.dist(c,coord),target) for target,n,coord,*_ in pads if target.startswith('U') and net==n]
  if pairs:
   dist,ic=min(pairs)
   pwr.append(dict(cap=ref,net=net,pin=ic,mm=round(dist,4)))
pwr.sort(key=lambda r:int(r['cap'][1:-2]))
save('bypass',pwr)
save('net-lengths',{n:dict(length_mm=round(bynet[n],5),vias=via[n],widths_mm=sorted(widths[n])) for n in sorted(set(via)|set(bynet))})
save('via-gaps',dict(copper_overlaps=vip,nearest=sorted(minvia)[:50]))
save('keepin',sorted(edgegap)[:60])
save('vias',allvs)
summary=dict(footprints=len(refs),sides=sides,castellations=len(cast),bottom_ground_lands=len(inner),layers=b.GetCopperLayerCount(),min_courtyard_to_land_mm=min(edgegap),zones=planes,via_to_pad_overlaps=len(vip),via_to_pad_min_gap_mm=min(minvia),via_count=sum(via.values()),ground_vias=via['GND'],via_sizes_mm=viasizes,segments=ntrace,track_length_mm=round(sum(bylayer.values()),4),track_length_by_layer_mm={l:round(v,4) for l,v in bylayer.items()},min_trace_mm=min(min(s) for s in widths.values() if s),non_45=orth,rf=rf,usb_mm={n:round(bynet[n],5) for n in ['/MODEM_USB_DP','/MODEM_USB_DN']},decoupling_cap_count=len(pwr),decoupling_median_mm=statistics.median(r['mm'] for r in pwr))
save('measurements',summary)
print(json.dumps(summary,indent=1))
if vip:print('overlap',vip[:25])
