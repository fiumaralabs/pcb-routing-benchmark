"""Generate contest summaries from the final checks."""
import csv,datetime as dt,json,hashlib,statistics,math
from pathlib import Path
from collections import Counter
def read(name):return json.loads(Path(name).read_text())
def sha(name):return hashlib.sha256(Path(name).read_bytes()).hexdigest()
m=read('metrics.json')
d=read('drc.json')
data=read('tscircuit.json')
native=read('solver-check.json')
replay=read('replay-check.json')
record=read('recording-check.json')
base=read('prep-drc.json')
baseline=len(base['unconnected_items'])
assert baseline==315 and not any(d[k] for k in ('schematic_parity','unconnected_items','violations'))
assert not m['unrouted'] and m['rf_reference_full'] and replay['geometry_equal'] and record['final_plot_matches_board']
assert all(n==1 for n in [m['zones']['In'+str(i)+'.Cu']['polygons'] for i in range(1,5)])
assert m['all_pad_records']==m['verified_pad_records']
assert m['via_count']==data['stats']['vias']
with open('via-review.csv','w',newline='') as f:
    c=csv.writer(f)
    c.writerow(['KiCad X (mm)','KiCad Y (mm)','Layer','Pad','Net','Via center inside pad','Drill overlaps pad','Overlap'])
    for p in sorted(m['vip'],key=lambda p:(p['pin'],p['location'])):
        kind='Exposed ground pad' if p['pin'] in ('U8.9','U5.49') else 'Drill' if p['drill_overlap'] else 'Annulus only'
        c.writerow([*p['location'],p['layer'],p['pin'],p['net'],p['center'],p['drill_overlap'],kind])
with open('decoupling.csv','w',newline='') as f:
    c=csv.writer(f)
    c.writerow(['Capacitor pin','Net','Assigned IC pin','Distance (mm)','Nearest same-net IC pin','Nearest distance (mm)'])
    for ref,v in sorted(m['decoupling'].items(),key=lambda z:int(z[0][1:])):
        c.writerow([ref+'.1',v['net'],v['target'],v['target_mm'],v['nearest'],v['mm']])
visual=[
 'The modem occupies the left half, with its capacitor bank in a straight row beside the castellations.',
 'The LTE, GNSS and BLE labels make the three launches easy to follow along the top. The optional GNSS and BLE sites show bare lands in the base assembly.',
 'The host and flash fit tightly on the right. Most of the visible layer changes cluster around the host, especially near Q1 and the flash bus.'
]
methods=[
 'Only J20 was fixed initially. The tscircuit PackSolver2 placed the remaining footprints with net weights, component groups, packing priorities and courtyard constraints.',
 'The tscircuit KRT, FanoutSolver and ViaStitchSolver modules produced all traces and vias. Passes reused or rejected whole solutions. The tscircuit copper-pour solver supplied ground masks for stitching.',
 'A custom adapter preserved the input KiCad footprints, net assignments and project. KiCad refilled six imported zone definitions, checked connectivity and parity, and exported the views.',
 'The initial automatic pass left opens. Alternate job orders, grid origins, layer costs, power fanouts and ground stitching closed them. No hand-placed components or manually drawn tracks were used.'
]
limits=[
 'The automatic flow needed a custom footprint and zone adapter, repeated solves and independent clearance checks.',
 'Forty via drills overlap top lands, including seven in the U5 and U8 exposed ground pads. Plan for filled, copper-capped vias and confirm the construction with the fabricator before release.',
 'The longest assigned bypass distance is C22 to U3.24 at 6.96 mm. The power fills are continuous but share their layers with some signal tracks.',
 'The RF width, net-class clearance and reference coverage were checked geometrically. The 50-ohm target, return paths, power integrity and assembled hardware have not been electrically validated.'
]
rf=m['rf']
ble=['HOST_RF','RF_MATCH1','RF_MATCH2','BLE_UFL']
ble_main=round(sum(rf[n]['main_mm'] for n in ble),6)
ble_all=round(sum(rf[n]['total_mm'] for n in ble),6)
samples=sum(s['reference_samples'] for s in rf.values())
rf_paths={'LTE':rf['LTE_ANT']['main_mm'],'GNSS':rf['GNSS_ANT']['main_mm'],'BLE':ble_main}
n=m['nets_mm']
usb=round(abs(n['MODEM_USB_DN']-n['MODEM_USB_DP']),6)
severity=Counter(q['severity'] for q in d['violations'])
start=dt.datetime(2026,12,14,9,44,tzinfo=dt.timezone.utc)
now=dt.datetime.now(dt.timezone.utc)
elapsed=round((now-start).total_seconds())
r={
 'status':'complete','tool':'tscircuit','version':native['versions']['tscircuit'],'kicad_version':d['kicad_version'],
 'placed':m['footprints'],'top':m['top'],'bottom':m['bottom'],'nets':m['named_nets'],'pad_records_verified':m['verified_pad_records'],'electrical_pads':m['electrical_pads'],
 'initial_unconnected':baseline,'connected':baseline-m['unrouted'],'unconnected':m['unrouted'],'completion_percent':100,'errors':severity['error'],'drc_errors':severity['error'],'warnings':severity['warning'],'violations':len(d['violations']),'parity':len(d['schematic_parity']),'schematic_parity':len(d['schematic_parity']),
 'drc_flags':['--severity-all','--schematic-parity'],'original_project_unchanged':m['project_matches'],'ignored_checks_from_input_project':[x['key'] for x in d['ignored_checks']],
 'board_size_mm':m['dimensions_mm'],'board_area_mm2':m['area_mm2'],'layers':m['layers'],'stackup':'JLC06161H-3313','thickness_mm':m['thickness_mm'],'castellations':m['castellations'],'pitch_mm':m['edge_pitch_mm'],'bottom_ground_lands':m['bottom_lands'],'castellation_to_courtyard_min_mm':m['min_courtyard_gap_mm'],'castellation_to_pad_min_mm':m['min_copper_pad_gap_mm'],
 'vias':m['via_count'],'via_sizes_mm':m['via_sizes_mm'],'via_center_in_pad':m['pad_center_hits'],'via_drill_overlapping_pad':m['drill_hits'],'via_land_overlaps':m['land_overlaps'],'thermal_vias_in_exposed_pads':sum(q['pin'] in ('U5.49','U8.9') for q in m['vip']),
 'segments':m['segments'],'track_length_mm':m['track_length_mm'],'min_track_mm':m['min_trace_mm'],'min_clearance_rule_mm':.1,'layer_lengths_mm':m['layer_length_mm'],'zones':m['zones'],
 'rf':rf,'rf_vias':sum(q['vias'] for q in rf.values()),'rf_main_paths_mm':rf_paths,'rf_width_mm':.199,'rf_gap_rule_mm':.15,'rf_main_sum_mm':m['rf_main_sum_mm'],'rf_total_including_shunts_mm':m['rf_all_mm'],'rf_ground_reference_samples':samples,'rf_ground_reference_all_pass':m['rf_reference_full'],'rf_impedance_target_ohm':50,'rf_impedance_measured':False,
 'usb_delta_mm':usb,'decoupling_capacitors':m['decoupling_count'],'decoupling_median_mm':m['decoupling_target_median_mm'],'decoupling_nearest_ic_median_mm':m['nearest_ic_median_mm'],'decoupling_metric':'Euclidean XY pad-center distance from pin 1 to the assigned IC supply or bypass pin. See decoupling.csv.',
 'frames':record['total'],'reconstructed':True,'recording':record,'solver_jobs':m['solver_jobs'],'replay_geometry_equal':replay['geometry_equal'],'solver_tools':native['versions'],
 'run_started_utc':start.isoformat(),'reported_utc':now.replace(microsecond=0).isoformat(),'wall_clock_seconds':elapsed,'wall_clock_minutes':round(elapsed/60,2),'heypcb_spend_usd':0,'cost_note':'No paid routing service used. Model and local compute costs were not metered here.',
 'visual_verdict':visual,'method':methods,'limitations':limits,'blocked':False,'blocking_error':None,
 'files':{p:sha(p) for p in ['out/c1.kicad_pcb','out/c1.kicad_pro','combined.png','top3d.png','drc.json','metrics.json','decoupling.csv','via-review.csv','frames/log.jsonl','packing.json','tscircuit.json','replay-check.json','solver-check.json','recording-check.json']}
}
Path('result.json').write_text(json.dumps(r,indent=2)+'\n')
table='\n'.join(f'| {key} | {v["main_mm"]:.3f} | {v["total_mm"]:.3f} | {v["vias"]} |' for key,v in rf.items())
verdict='\n'.join('- '+s for s in visual)
report=f"""# SOM-C1 · tscircuit layout

**315 of 315 connections complete.** KiCad {d['kicad_version']} found **0 unconnected items, 0 errors, 0 warnings and 0 schematic parity issues** on the saved [board](out/c1.kicad_pcb). The [all-severity DRC](drc.json) used the original project rules, including its five pre-existing ignored check categories.

[KiCad project](out/c1.kicad_pro) · [Top assembly](top3d.png) · [Combined routing](combined.png) · [Machine-readable results](result.json)

## Layout and checks

| Measure | Result |
|---|---|
| Outline | 33 × 31 mm on Edge.Cuts, 1,023 mm² |
| Stack | Six layers, 1.6 mm, JLC06161H-3313, original stackup retained |
| Parts and nets | 78 footprints on top including J20, none below, 126 named nets |
| Footprint parity | All 540 pad records checked, including the 441 electrical pads |
| Interface | 56 half-holes at 1.27 mm pitch, 14 per edge, six bottom GND lands |
| Closest castellation clearance | {m['min_courtyard_gap_mm']:.3f} mm to the R91 courtyard at pad 27, {m['min_copper_pad_gap_mm']:.3f} mm to its copper pad |
| Tracks | {m['segments']} segments, {m['track_length_mm']:.3f} mm of planar centerline, 0.100 mm minimum width and clearance rule |
| Through vias | {m['via_count']} total, 159 at 0.30/0.15 mm and 7 at 0.40/0.20 mm, pad/drill |
| Decoupling | {m['decoupling_target_median_mm']:.3f} mm median over 23 assigned capacitor-to-IC pairs, {m['nearest_ic_median_mm']:.3f} mm using the nearest IC pad on the same net |
| Recording | 293 [logged SVG frames](frames/log.jsonl), reconstructed from the accepted solver outputs |
| Run | Approximately {elapsed//60} min {elapsed%60:02d} s including search, rendering, recording and replay. No heyPCB spend. Model and local compute costs were not metered. |

## Three observations from the renders

{verdict}

## RF and power

All six RF50 nets use 0.199 mm F.Cu traces, a 0.150 mm class clearance and a surrounding ground pour over In1 GND. All {samples:,} samples across the routed trace widths fell over filled In1 ground. The sample spacing was at most 0.020 mm along the traces, with five positions across each width. **50 Ω is the design target.** The layout has not undergone impedance measurement or an electromagnetic simulation.

| RF50 net | Main path, mm | Including shunts, mm | Vias |
|---|---:|---:|---:|
{table}

The BLE path through L4–L6 totals {ble_main:.3f} mm of track, or {ble_all:.3f} mm with the three shunt branches. These lengths exclude the distances inside the components. The two USB traces measure {n['MODEM_USB_DN']:.3f} and {n['MODEM_USB_DP']:.3f} mm, with one via each. The four crystal nets stay on top without vias.

In1 provides the RF reference. In2 carries VIN, In3 carries VDD_HOST_1V8, and In4, top and bottom have GND pours. Each inner pour has a single connected filled polygon. Some signal routes also use In2, In3 and In4. The modem has a 0.68 mm top feed from J20.7 to C2, a 0.44–0.50 mm capacitor bank and two plane drops at U3.42 and U3.43. U1's switch connection is {n['U1_SW']:.3f} mm long and 0.32 mm wide. The longest [assigned bypass distance](decoupling.csv) is C22 to U3.24 at 6.96 mm. The distances use pad centers in the board plane.

## Manufacturing review

**Plan for filled and copper-capped vias.** The [via review](via-review.csv) lists 40 drills overlapping top lands, including seven thermal vias on the exposed pads of U5 and U8. Of the 40, 37 have their center inside a land. Three additional annuli overlap lands without the drill touching. Confirm the via process and castellation tolerances with the fabricator before release. The board has not been built or electrically tested.

## What the tools did

The installed tscircuit {native['versions']['tscircuit']} packer, `PackSolver2`, selected positions and rotations from net weights, package groups, priorities and courtyard constraints. Only J20 was fixed at the outset. The [packing records](packing.json) preserve the staged inputs and solver outputs.

A single routing pass left opens around the host and Q1. The flow needed a custom KiCad adapter, alternate routing orders, layer costs, grid settings and local supply groups. Tscircuit KRT produced 143 accepted jobs, FanoutSolver produced 35, and ViaStitchSolver produced 31. Four dense-pin searches used 0.080 or 0.085 mm raster clearance to compensate for grid rounding. Every accepted route had to pass a separate geometric check at the full project spacing and the final KiCad DRC. No project rule was lowered.

The adapter transferred entire automatic routes and the original pad definitions. Tscircuit's copper-pour solver supplied the ground masks for via stitching. KiCad refilled the six imported zone definitions and checked the result. A [fresh replay](replay-check.json) reproduced identical component, copper, zone and label geometry. See the [solver records](tscircuit.json), [audit](metrics.json) and [reproduction instructions](code/README.md).

The combined view shows all six trace layers before opaque fills. The 3D view uses the supplied model envelopes and DNP flags. The [recording](recording-check.json) reveals 78 placements, 209 routing jobs and six pours. Each log row is marked reconstructed. Times are elapsed seconds at SVG export, and the open counts come from KiCad connectivity on each intermediate board. The [last frame](frames/0293.svg) matches a fresh export of the filled board.
"""
Path('result.md').write_text(report)
print('Reports written',elapsed,'seconds',r['rf_main_paths_mm'],r['rf_ground_reference_samples'])
