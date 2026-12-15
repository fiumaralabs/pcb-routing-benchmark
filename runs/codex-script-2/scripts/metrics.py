import pcbnew as p,json,math,statistics,collections
b=p.LoadBoard('out/c1.kicad_pcb');fs={f.GetReference():f for f in b.GetFootprints()}
def xy(q):return [p.ToMM(q.x),p.ToMM(q.y)]
def dist(a,c):return math.hypot(*[x-y for x,y in zip(xy(a),xy(c))])
tracks=[t for t in b.GetTracks() if not isinstance(t,p.PCB_VIA)];vias=[t for t in b.GetTracks() if isinstance(t,p.PCB_VIA)]
rf={}
for t in b.GetTracks():
 n=t.GetNetname()
 if not any(s in n for s in ['LTE_ANT','GNSS_ANT','HOST_RF','RF_MATCH','BLE_UFL']):continue
 d=rf.setdefault(n,{'length_mm':0,'vias':0,'widths_mm':set(),'layers':set()})
 if isinstance(t,p.PCB_VIA):d['vias']+=1
 else:d['length_mm']+=p.ToMM(t.GetLength());d['widths_mm'].add(p.ToMM(t.GetWidth()));d['layers'].add(b.GetLayerName(t.GetLayer()))
for d in rf.values():d['length_mm']=round(d['length_mm'],4);d['widths_mm']=sorted(d['widths_mm']);d['layers']=sorted(d['layers'])
decaps=[]
for r,f in fs.items():
 if not r.startswith('C'):continue
 for q in f.Pads():
  n=q.GetNetname()
  if n not in ['VIN','VDD_HOST_1V8','MODEM_IO_1V8','/Host and flash/HOST_DECA','/Host and flash/HOST_DECD']:continue
  pins=[(dist(q.GetPosition(),z.GetPosition()),ref,z.GetNumber()) for ref,g in fs.items() if ref.startswith('U') for z in g.Pads() if z.GetNumber() and z.GetNetname()==n]
  if pins:
   dd,ref,num=min(pins);decaps.append({'capacitor':r,'net':n,'nearest_ic':ref,'pin':num,'pad_center_distance_mm':round(dd,4)})
via_in_pad=[]
for t in vias:
 for ref,f in fs.items():
  if ref=='J20':continue
  for z in f.Pads():
   if z.GetNumber() and z.GetAttribute()==p.PAD_ATTRIB_SMD and z.IsOnLayer(p.F_Cu) and z.HitTest(t.GetPosition()):
    via_in_pad.append({'via':t.m_Uuid.AsString(),'net':t.GetNetname(),'position_mm':xy(t.GetPosition()),'footprint':ref,'pad':z.GetNumber(),'diameter_mm':p.ToMM(t.GetWidth()),'drill_mm':p.ToMM(t.GetDrillValue())});break
  else:continue
  break
layer_length=collections.defaultdict(float)
for t in tracks:layer_length[b.GetLayerName(t.GetLayer())]+=p.ToMM(t.GetLength())
d={'footprints':len(fs),'top_footprints':sum(not f.IsFlipped() for f in fs.values()),'bottom_footprints':sum(f.IsFlipped() for f in fs.values()),'width_mm':33,'height_mm':31,'area_mm2':1023,'copper_layers':b.GetCopperLayerCount(),'vias':len(vias),'track_segments':len(tracks),'track_length_mm':round(sum(p.ToMM(t.GetLength()) for t in tracks),3),'layer_track_length_mm':{k:round(v,3) for k,v in layer_length.items()},'rf':rf,'decoupling_median_mm':round(statistics.median(d['pad_center_distance_mm'] for d in decaps),4),'decoupling':sorted(decaps,key=lambda d:d['pad_center_distance_mm'],reverse=True),'via_in_pad_count':len(via_in_pad),'zones':len(list(b.Zones()))}
json.dump(d,open('metrics.json','w'),indent=2);json.dump(via_in_pad,open('via-in-pad.json','w'),indent=2)
print(json.dumps({k:v for k,v in d.items() if k not in ['decoupling','rf']},indent=2));print(json.dumps(rf,indent=2))
