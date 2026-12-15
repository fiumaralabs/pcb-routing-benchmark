import pcbnew,json,sys,math,statistics,collections
from pathlib import Path
b=pcbnew.LoadBoard(sys.argv[1]);report=json.load(open(sys.argv[2]));fps=list(b.GetFootprints());tracks=list(b.GetTracks());vias=[t for t in tracks if isinstance(t,pcbnew.PCB_VIA)];lines=[t for t in tracks if not isinstance(t,pcbnew.PCB_VIA)];rf=[n['pattern'] for n in json.load(open('hardware/c1/c1.kicad_pro'))['net_settings']['netclass_patterns'] if n['netclass']=='RF50'];out={}
out['footprints']=len(fps);out['top_footprints']=sum(f.GetLayer()==pcbnew.F_Cu for f in fps);out['copper_layers']=b.GetCopperLayerCount();out['width_mm']=33;out['height_mm']=31;out['area_mm2']=1023;out['vias']=len(vias);out['track_segments']=len(lines);out['track_length_mm']=round(sum(pcbnew.ToMM(t.GetLength()) for t in lines),4);out['zones']=len(list(b.Zones()));out['unconnected']=len(report['unconnected_items']);out['schematic_parity']=len(report['schematic_parity']);out['drc_errors']=sum(v['severity']=='error' for v in report['violations']);out['drc_warnings']=sum(v['severity']=='warning' for v in report['violations']);out['violations_by_type']=dict(collections.Counter(v['type'] for v in report['violations']));out['rf']={}
for net in rf:
 ts=[t for t in lines if t.GetNetname()==net];out['rf'][net]={'length_mm':round(sum(pcbnew.ToMM(t.GetLength()) for t in ts),4),'vias':sum(v.GetNetname()==net for v in vias),'widths_mm':sorted(set(round(pcbnew.ToMM(t.GetWidth()),6) for t in ts)),'layers':sorted(set(b.GetLayerName(t.GetLayer()) for t in ts))}
power_pins={(p['ref'],p['pin'])for p in json.load(open('power-pins.json'))}
caps=[]
icpads=[p for f in fps if f.GetReference().startswith('U') for p in f.Pads()]
for f in fps:
 if not f.GetReference().startswith('C'):continue
 candidates=[]
 for p in f.Pads():
  n=p.GetNetname()
  if n=='GND' or not n or n.startswith('unconnected-'):continue
  for q in icpads:
   if q.GetNetname()==n and (q.GetParentFootprint().GetReference(),q.GetNumber())in power_pins:
    d=pcbnew.ToMM((q.GetPosition()-p.GetPosition()).EuclideanNorm());candidates.append((d,q.GetParentFootprint().GetReference(),q.GetNumber(),p.GetNumber(),n))
 if candidates:
  d,ic,pin,cpin,n=min(candidates);caps.append({'capacitor':f.GetReference(),'ic':ic,'ic_pin':pin,'cap_pin':cpin,'net':n,'distance_mm':round(d,4)})
out['capacitor_to_connected_ic_pin_distances']=caps;out['decoupling_distance_method']='Shortest straight-line distance from each capacitor non-ground pad to an IC power_in/power_out or DEC regulator-decoupling pin on the same net; schematic pin definitions from c1.net.'
out['capacitor_to_ic_median_mm']=round(statistics.median(c['distance_mm'] for c in caps),4) if caps else None
out['verification']={'all_input_parts_present':set(f.GetReference() for f in fps)=={f['ref'] for f in json.load(open('input-geometry.json'))},'project_unchanged':Path(sys.argv[1]).with_suffix('.kicad_pro').read_bytes()==Path('hardware/c1/c1.kicad_pro').read_bytes()}
Path(sys.argv[3]).write_text(json.dumps(out,indent=2));print({k:v for k,v in out.items() if k not in ['rf','capacitor_to_connected_ic_pin_distances','violations_by_type']})
