from common import *
import math,statistics,collections,sys
b=p.LoadBoard(str(ROOT/'out/c1.kicad_pcb'));fps={f.GetReference():f for f in b.GetFootprints()}
report=json.load(open(ROOT/'drc.json'))
rf={};lengths=collections.defaultdict(float);widths=collections.defaultdict(set);via_counts=collections.Counter();vias=[]
for t in b.GetTracks():
 name=t.GetNetname()
 if isinstance(t,p.PCB_VIA):via_counts[name]+=1;vias.append(t)
 else:lengths[name]+=p.ToMM(t.GetLength());widths[name].add(round(p.ToMM(t.GetWidth()),6))
for name in [n.GetNetname() for n in b.GetNetsByNetcode().values()]:
 if name in ['/Modem and SIM/LTE_ANT','/GNSS/GNSS_ANT','/Host and flash/HOST_RF','/Host and flash/RF_MATCH1','/Host and flash/RF_MATCH2','/Host and flash/BLE_UFL']:
  rf[name]={'length_mm':round(lengths[name],4),'vias':via_counts[name],'widths_mm':sorted(widths[name]),'layers':sorted({b.GetLayerName(t.GetLayer()) for t in b.GetTracks() if t.GetNetname()==name and not isinstance(t,p.PCB_VIA)})}
caps={**{f'C{i}':'U3' for i in [2,3,4,5,6,7,22]},**{f'C{i}':'U1' for i in [1,8,9]},**{f'C{i}':'U5' for i in [30,31,32,33,34,35,36,37,39]},'C43':'U8','C80':'U10','C81':'U10'}
dec=[]
for ref,ic in caps.items():
 choices=[]
 for a in fps[ref].Pads():
  if a.GetNetname() in ['','GND']:continue
  for c in fps[ic].Pads():
   if c.GetNetCode()==a.GetNetCode():choices.append((math.dist(xy(a.GetPosition()),xy(c.GetPosition())),c.GetNumber()))
 if choices:
  d,n=min(choices);dec.append({'capacitor':ref,'ic':ic,'pin':n,'pad_center_distance_mm':round(d,4)})
vip=[]
for t in vias:
 q=t.GetPosition()
 for f in fps.values():
  if f.GetReference()=='J20':continue
  for pad in f.Pads():
   if pad.IsOnLayer(p.F_Cu) and pad.GetNumber() and pad.GetBoundingBox().Contains(q):vip.append({'ref':f.GetReference(),'pad':pad.GetNumber(),'net':t.GetNetname(),'position_mm':xy(q)});break
counts=collections.Counter((x.get('severity'),x['type']) for x in report.get('violations',[]))
output={'footprints':len(fps),'top_footprints':sum(not f.IsFlipped() for f in fps.values()),'copper_layers':b.GetCopperLayerCount(),'width_mm':33,'height_mm':31,'area_mm2':1023,'vias':len(vias),'via_in_pad_count':len(vip),'via_in_pad':vip,'track_segments':sum(not isinstance(t,p.PCB_VIA) for t in b.GetTracks()),'total_track_length_mm':round(sum(lengths.values()),3),'unconnected':len(report.get('unconnected_items',[])),'drc_errors':sum(n for (severity,kind),n in counts.items() if severity=='error'),'drc_warnings':sum(n for (severity,kind),n in counts.items() if severity=='warning'),'schematic_parity':len(report.get('schematic_parity',[])),'rf':rf,'decoupling_median_mm':round(statistics.median(x['pad_center_distance_mm'] for x in dec),4),'decoupling':dec,'usb_lengths_mm':{n:round(lengths[n],4) for n in ['/MODEM_USB_DP','/MODEM_USB_DN']},'frames':sum(1 for _ in open(ROOT/'frames/log.jsonl')),'heyPCB_spend_usd':0}
open(ROOT/'metrics.json','w').write(json.dumps(output,indent=2))
print(json.dumps({k:v for k,v in output.items() if k not in ['decoupling','via_in_pad']},indent=2))
