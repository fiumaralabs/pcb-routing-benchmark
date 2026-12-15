import json,time,datetime,hashlib
from pathlib import Path
load=lambda s:json.loads(Path(s).read_text())
m=load('metrics.json'); d=load('drc.json'); v=load('verification.json'); rec=load('recording.json'); rf=load('rf-reference.json')
now=time.time(); start=Path('PREP.md').stat().st_birthtime
verdict=[
'The modem occupies the left half, with the GNSS receiver above the host and a clear perimeter for the castellated lands.',
'The three U.FL feeds are short; the BLE matching chain is compact, while the host fanout and nearby decouplers are visibly dense.',
'The outline and component courtyards are clear, but the high via count and extensive via-in-pad use make this a demanding assembly.'
]
limitations=[
'RF geometry follows the supplied nominal 50-ohm dimensions; no electromagnetic simulation, impedance coupon measurement, antenna tuning, thermal test, or powered hardware validation was performed.',
'180 vias intersect top SMD pads. Specify filled and capped via-in-pad fabrication; tenting alone is insufficient for those pads.',
'The 3D view displays all optional/DNP parts fitted and uses generated envelope models for missing custom 3D models. Original DNP flags are retained in the delivered board.',
'Decoupling distance is the straight-line distance from each supply capacitor pad center to the nearest IC pad on the same supply net; it is not routed loop length.',
'Freerouting completed digital routing after scripted escapes and repairs. Its outline checks did not reliably model the castellations; final acceptance used KiCad DRC with the supplied project settings.',
'The all-layer combined export is dominated by opaque ground fills. render/top.png provides a clearer view of top routing.'
]
result={
 'status':'completed','blocked':False,'blocking_error':None,
 'board':'out/c1.kicad_pcb','baseline_unconnected':315,
 'drc':{'unconnected':len(d['unconnected_items']),'violations':len(d['violations']),'errors':sum(x.get('severity')=='error' for x in d['violations']),'warnings':sum(x.get('severity')=='warning' for x in d['violations']),'schematic_parity':len(d['schematic_parity']),'severity_all':True,'inherited_ignored_checks':d['ignored_checks'],'report':'drc.json'},
 'metrics':m,'verification':v,'rf_reference':rf,'recording':rec,
 'stackup':'JLC06161H-3313, six layers, 1.6 mm; supplied stackup retained',
 'layer_usage':{'F.Cu':'Components, RF and short escapes, GND fill','In1.Cu':'GND reference plane','In2.Cu':'Signals','In3.Cu':'VIN and VDD_HOST_1V8 power planes','In4.Cu':'Signals','B.Cu':'GND fill and J20 lands; no signal tracks or components'},
 'timing':{'start_approx_local':datetime.datetime.fromtimestamp(start).astimezone().isoformat(),'finished_local':datetime.datetime.fromtimestamp(now).astimezone().isoformat(),'wall_clock_seconds_approx':round(now-start,1),'wall_clock_minutes_approx':round((now-start)/60,2),'start_basis':'Creation time of the copied PREP.md input file'},
 'cost':{'heypcb_usd':0,'paid_external_api_calls':0,'model_inference_cost_usd':None,'note':'Model inference cost is not exposed in this environment.'},
 'tools':{'KiCad':'10.0.5 pcbnew Python API and kicad-cli; no GUI','Freerouting':'2.6.0 with Java 25','rendering':'KiCad CLI 3D and SVG; CairoSVG for PNG conversion'},
 'tool_capabilities':['Scripted placement, fixed edge-pad preservation, RF and power routing, via placement, six-layer pours, DSN/SES routing interchange, DRC and schematic parity verification, SVG/PNG/3D exports.'],
 'limitations':limitations,'visual_verdict':verdict,'renders_inspected':['top3d.png','combined.png','render/top.png'],
 'deliverables':{'pcb':'out/c1.kicad_pcb','project':'out/c1.kicad_pro','schematic':'out/c1.kicad_sch','combined_render':'combined.png','top_3d':'top3d.png','drc':'drc.json','report':'result.md','recording':'frames/log.jsonl','via_in_pad_locations':'via-in-pad.json'},
 'board_sha256':hashlib.sha256(Path('out/c1.kicad_pcb').read_bytes()).hexdigest()
}
assert result['board_sha256']==rec['canonical_sha256']
assert all(result['drc'][k]==0 for k in ['unconnected','violations','errors','warnings','schematic_parity'])
Path('result.json').write_text(json.dumps(result,indent=2)+'\n')
rows='\n'.join(f"| {n.split('/')[-1]} | {x['length_mm']:.4f} | 0.199 | 0 |" for n,x in sorted(m['rf'].items()))
text=f'''Completed: all 78 footprints placed on top and fully routed on a 33 × 31 mm castellated module. Final KiCad DRC reports **0 unconnected, 0 errors, 0 warnings, and 0 schematic-parity issues**. The supplied rules, net classes, pad nets, J20 geometry and numbering are preserved; the supplied ignored-check settings remain unchanged.

| Measure | Result |
| --- | ---: |
| Board area | 1,023 mm² |
| Copper layers / thickness | 6 / 1.6 mm |
| Footprints, top / bottom | 78 / 0 |
| Vias | 241 |
| Track length / segments | 935.016 mm / 596 |
| Median decoupling distance | 1.7589 mm |
| Initial / final unconnected | 315 / 0 |
| Recording | 289 SVG frames: 201 actual, 88 reconstructed |
| Approximate elapsed time | {(now-start)/60:.1f} minutes |
| heyPCB spend | $0 |

Model inference cost was unavailable. Decoupling distance measures capacitor supply-pad center to the nearest IC pad on the same net; 22 capacitors are included. Per-capacitor measurements are in [metrics.json](metrics.json).

All RF traces are on F.Cu, with 0.199 mm width, the supplied 0.150 mm clearance, and no vias. In1 is the dedicated GND reference; 894 samples across the RF trace centers and edges found no missing reference copper. These are geometry checks, not a measured impedance result.

| RF net | Copper length, mm | Width, mm | Vias |
| --- | ---: | ---: | ---: |
{rows}

The stack retains JLC06161H-3313: F.Cu components/RF/GND, In1 GND, In2 signals, In3 VIN/1V8 power, In4 signals, and B.Cu GND. Bottom copper has no signal tracks or components. A 0.5 mm top VIN trunk joins the modem bypass bank and supply pins. Castellation keep-ins passed the scripted bounds check.

Visual verdict, after inspecting the final 3D, combined, and top-copper renders:

{verdict[0]}  
{verdict[1]}  
{verdict[2]}

**Fabrication:** 180 vias intersect SMD pads; specify filled and capped via-in-pad processing. Locations are in [via-in-pad.json](via-in-pad.json). The supplied provisional footprints remain provisional. The 3D preview fits all optional/DNP parts and uses generated envelopes where custom models were missing; the production board retains its original DNP flags.

pcbnew scripting handled placement, RF/power escapes, planes and repairs. Freerouting 2.6.0 completed digital routing; KiCad 10.0.5 CLI provided the final DRC and renders. Freerouting's outline checks were unsuitable for judging half-hole castellations, so KiCad supplied the acceptance result. No GUI was used. No RF simulation, tuning, thermal testing, or powered hardware validation was performed.

Open [out/c1.kicad_pro](out/c1.kicad_pro) with its adjacent PCB and schematics; retain the sibling hardware/lib directory for the relative libraries. [combined.png](combined.png) contains every requested layer; opaque ground fills dominate that view, so [render/top.png](render/top.png) is also supplied. [top3d.png](top3d.png) is the inspected top view. [frames/log.jsonl](frames/log.jsonl) marks reconstructed frames explicitly.

Final check: `kicad-cli pcb drc --severity-all --schematic-parity --format json -o drc.json out/c1.kicad_pcb`. Full results: [drc.json](drc.json), [verification.json](verification.json), and [result.json](result.json).
'''
Path('result.md').write_text(text)
Path('frames/README.md').write_text('''289 SVG frames exported with F.Cu, In1.Cu, In2.Cu, In3.Cu, In4.Cu, B.Cu, F.Silkscreen, Edge.Cuts and F.Fab.

Frames 0001–0201 are actual saved working states, including the placement revision and manual routing work. Frames 0202–0289 reconstruct the final routing net by net, followed by the final plane fills; each is explicitly marked reconstructed:true in log.jsonl. Freerouting returned final SES files rather than a complete sequence of routable intermediate boards.

The log contains one record per SVG. Five duplicate frame IDs created during an early placement-script restart were normalized by retaining the last record for each frame; log-raw.jsonl preserves the original log. t is a Unix timestamp; unrouted is pcbnew's current connectivity count. Counts before plane filling include connections completed by the final zones.
''')
print(json.dumps({'status':'completed','minutes':result['timing']['wall_clock_minutes_approx'],'frames':rec['frames'],'drc':result['drc']['violations']}))
