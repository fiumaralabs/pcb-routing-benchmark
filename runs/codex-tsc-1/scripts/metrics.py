import json,sys,math,statistics,collections
from pathlib import Path
import pcbnew as p
boardpath=Path(sys.argv[1]) if len(sys.argv)>1 else Path('out/c1.kicad_pcb')
drcpath=Path(sys.argv[2]) if len(sys.argv)>2 else Path('drc.json')
b=p.LoadBoard(str(boardpath));d=json.loads(drcpath.read_text());geo=json.loads(Path('input-geometry.json').read_text())
rf=[n['pattern'] for n in geo['netclasses']['netclass_patterns'] if n['netclass']=='RF50']
tracks=[t for t in b.GetTracks() if not isinstance(t,p.PCB_VIA)];vias=[t for t in b.GetTracks() if isinstance(t,p.PCB_VIA)]
length=lambda ts:sum(p.ToMM(t.GetLength()) for t in ts)
rfstats={n:{'length_mm':round(length([t for t in tracks if t.GetNetname()==n]),4),'vias':sum(t.GetNetname()==n for t in vias),'widths_mm':sorted(set(round(p.ToMM(t.GetWidth()),6) for t in tracks if t.GetNetname()==n)),'layers':sorted(set(b.GetLayerName(t.GetLayer()) for t in tracks if t.GetNetname()==n))} for n in rf}
fps={f.GetReference():f for f in b.GetFootprints()}
capdist=[]
for f in b.GetFootprints():
 if not f.GetReference().startswith('C'):continue
 for pad in f.Pads():
  net=pad.GetNetname()
  if not any(w in net.upper() for w in ['VIN','VDD','VCC','DEC','REG']):continue
  matches=[(u.GetReference(),q) for u in b.GetFootprints() if u.GetReference().startswith('U') for q in u.Pads() if q.GetNetname()==net]
  if not matches:continue
  owner,pin=min(matches,key=lambda item:(pad.GetPosition()-item[1].GetPosition()).EuclideanNorm())
  capdist.append({'reference':f.GetReference(),'net':net,'ic':owner,'pin':pin.GetNumber(),'distance_mm':round(p.ToMM((pad.GetPosition()-pin.GetPosition()).EuclideanNorm()),4)})
geom_errors=[]
for f in geo['parts']:
 fp=fps[f['ref']];a=math.radians(fp.GetOrientationDegrees());origin=fp.GetPosition();remaining=list(fp.Pads())
 for old in f['pads']:
  expected=p.VECTOR2I(origin.x+round((old['offset']['x']*math.cos(a)-old['offset']['y']*math.sin(a))*1e6),origin.y-round((old['offset']['x']*math.sin(a)+old['offset']['y']*math.cos(a))*1e6))
  candidates=[pad for pad in remaining if pad.GetNumber()==old['number'] and pad.GetNetname()==old['net'] and (pad.GetPosition()-expected).EuclideanNorm()<=3]
  if not candidates:geom_errors.append(f"{f['ref']} pad {old['number']} position/net mismatch");continue
  pad=candidates[0];remaining.remove(pad)
  if (abs(p.ToMM(pad.GetSize().x)-old['width'])>1e-6 or abs(p.ToMM(pad.GetSize().y)-old['height'])>1e-6 or int(pad.GetShape())!=old['shape'] or abs(p.ToMM(pad.GetDrillSize().x)-old['drill'])>1e-6):geom_errors.append(f"{f['ref']} pad {old['number']} geometry mismatch")
errors=[e for e in d.get('violations',[]) if e['severity']=='error'];warnings=[e for e in d.get('violations',[]) if e['severity']=='warning']
result={'board':str(boardpath),'footprints':len(fps),'top_footprints':sum(not f.IsFlipped() for f in fps.values()),'copper_layers':b.GetCopperLayerCount(),'width_mm':33,'height_mm':31,'area_mm2':1023,'segments':len(tracks),'vias':len(vias),'track_length_mm':round(length(tracks),3),'tracks_by_layer':dict(collections.Counter(b.GetLayerName(t.GetLayer()) for t in tracks)),'zones_by_layer':dict(collections.Counter(b.GetLayerName(z.GetLayer()) for z in b.Zones())),'unconnected':len(d.get('unconnected_items',[])),'drc_errors':len(errors),'drc_warnings':len(warnings),'schematic_parity':len(d.get('schematic_parity',[])),'warnings_by_type':dict(collections.Counter(e['type'] for e in warnings)),'rf':rfstats,'decoupling_proxy':{'definition':'Nearest U-reference pad on the same VIN/VDD/VCC/DEC/REG-named net; pad-center distance, DNP included.','median_mm':round(statistics.median(x['distance_mm'] for x in capdist),4),'capacitors':capdist},'footprint_geometry_errors':geom_errors,'hole_diameters_mm':sorted(set(round(p.ToMM(v.GetDrillValue()),6) for v in vias)),'via_diameters_mm':sorted(set(round(p.ToMM(v.GetWidth()),6) for v in vias))}
print(json.dumps(result,indent=2))
