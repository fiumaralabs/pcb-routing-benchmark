import pcbnew as p,json,math,statistics,collections,sys
b=p.LoadBoard(sys.argv[1]);b.BuildConnectivity();mm=p.ToMM
fps={f.GetReference():f for f in b.GetFootprints()}
rf=['/Modem and SIM/LTE_ANT','/GNSS/GNSS_ANT','/Host and flash/HOST_RF','/Host and flash/RF_MATCH1','/Host and flash/RF_MATCH2','/Host and flash/BLE_UFL']
tracks=[t for t in b.GetTracks() if not isinstance(t,p.PCB_VIA)];vias=[t for t in b.GetTracks() if isinstance(t,p.PCB_VIA)]
rfs={n:{'length_mm':round(sum(mm(t.GetLength()) for t in tracks if t.GetNetname()==n),5),'widths_mm':sorted(set(round(mm(t.GetWidth()),5) for t in tracks if t.GetNetname()==n)),'layers':sorted(set(b.GetLayerName(t.GetLayer()) for t in tracks if t.GetNetname()==n)),'vias':sum(v.GetNetname()==n for v in vias)} for n in rf}
caprefs={'U3':['C2','C3','C4','C5','C6','C7','C22','C26'],'U1':['C1','C8','C9'],'U8':['C30'],'U5':['C31','C32','C33','C34','C35','C36','C37','C39','C43'],'U10':['C80','C81']}
dec=[]
for ic,refs in caprefs.items():
 for r in refs:
  ds=[(math.hypot(mm(c.GetPosition().x-a.GetPosition().x),mm(c.GetPosition().y-a.GetPosition().y)),a.GetNumber(),c.GetNumber(),c.GetNetname()) for c in fps[r].Pads() if c.GetNumber() and c.GetNetname()!='GND' for a in fps[ic].Pads() if a.GetNumber() and a.GetNetname()==c.GetNetname()]
  if ds:
   v=min(ds);dec.append({'ref':r,'ic':ic,'ic_pin':v[1],'cap_pin':v[2],'net':v[3],'distance_mm':round(v[0],4)})
plane=[z for z in b.Zones() if z.GetLayer()==b.GetLayerID('In1.Cu') and z.GetNetname()=='GND']
checks={}
for net in rf:
 samples=missing=0
 for t in tracks:
  if t.GetNetname()!=net:continue
  a=t.GetStart();e=t.GetEnd();num=max(2,int(mm(t.GetLength())/.05)+1)
  for i in range(num):
   q=p.VECTOR2I(round(a.x+(e.x-a.x)*i/(num-1)),round(a.y+(e.y-a.y)*i/(num-1)))
   ok=any(z.GetFilledPolysList(b.GetLayerID('In1.Cu')).Contains(q) for z in plane)
   samples+=1;missing+=not ok
 checks[net]={'samples':samples,'missing_reference_samples':missing}
result={'footprints':len(fps),'bottom_footprints':[r for r,f in fps.items() if f.GetLayer()!=p.F_Cu],'board_width_mm':33,'board_height_mm':31,'area_mm2':1023,'copper_layers':b.GetCopperLayerCount(),'tracks':len(tracks),'track_length_mm':round(sum(mm(t.GetLength()) for t in tracks),3),'vias':len(vias),'via_drill_histogram':dict(collections.Counter(round(mm(v.GetDrillValue()),5) for v in vias)),'unrouted':b.GetConnectivity().GetUnconnectedCount(False),'zones':len(list(b.Zones())),'rf':rfs,'rf_reference_check':checks,'decoupling_median_mm':round(statistics.median(d['distance_mm'] for d in dec),4),'decoupling':dec}
print(json.dumps(result,indent=2))
