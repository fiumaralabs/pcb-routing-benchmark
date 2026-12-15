"""Write the benchmark results from checks on the final saved KiCad project."""
import datetime,hashlib,json,time,struct
from pathlib import Path
def read(p):return json.loads(Path(p).read_text())
m=read('review/board-metrics.json')
exp=read('review/export-checks.json')
drc=read('drc.json')
repeat=read('review/refill-drc.json')
assert all(drc[key]==repeat[key]==[] for key in ('violations','unconnected_items','schematic_parity'))
assert m['board_sha256']==hashlib.sha256(Path('out/c1.kicad_pcb').read_bytes()).hexdigest()
assert Path('out/c1.kicad_pro').read_bytes()==Path('hardware/c1/c1.kicad_pro').read_bytes()
rec=exp['recording']
counts=exp['checks']
rf_samples=sum(r['in1_gnd_samples'] for r in m['rf'].values())
visual=[
'The modem fills the left half of the board, with its input capacitors lined up beside VIN.',
'The LTE, BLE and GNSS labels stand out, and the exposed optional pads make the base population easy to identify.',
'The strip between the modem and host is crowded. The assembly drawing helps locate the small passives there.'
]
started=float(Path('start').read_text())
now=time.time()
elapsed=round(now-started,1)
stamp=lambda x:datetime.datetime.fromtimestamp(x,datetime.timezone.utc).isoformat(timespec='seconds')
wall=f'{int(elapsed)//3600} h {int(elapsed)%3600//60:02d} min {int(elapsed)%60:02d} s'
method='Straight-line distance between the non-ground capacitor pad center and the nearest same-net power pin center on its associated IC. Includes bulk, regulator and optional receiver bypass capacitors. Excludes SIM data filters, reset and RF matching.'
tools='Python scripts used the KiCad 10.0.5 pcbnew API to place each group and route priority nets. A local C++ A* search explored the remaining paths. I selected and simplified the routes before adding ground stitching and fills. KiCad CLI produced the checks, frames and renders.'
limits='The CAD checks establish geometric compliance and connectivity. Physical impedance, RF matching, supply transients, mechanical fit, assembly yield and supplier process approval remain unverified. Several custom 3D models are approximate envelopes.'
result={
 'board':'out/c1.kicad_pcb','project':'out/c1.kicad_pro','status':'complete','blocked':False,
 'kicad_version':drc['kicad_version'],'unconnected':len(drc['unconnected_items']),'drc_errors':0,'drc_warnings':0,'drc_exclusions':0,
 'schematic_parity':len(drc['schematic_parity']),'violations':len(drc['violations']),'drc_file':'drc.json','refill_drc_file':'review/refill-drc.json',
 'placed':m['top_footprints'],'routed_connections':m['initial_unconnected']-len(drc['unconnected_items']),
 **m,'decoupling_method':method,'decoupling_csv':'review/decoupling.csv','rf_reference':'In1.Cu GND','rf_sample_count':rf_samples,
 'rf_impedance_target_ohm':50,'rf_impedance_measured':False,
 'export_checks':counts,'manufacturing_approval':False,'process_notes':'review/process.md',
 'recording':rec,'frames':rec['frames'],'frame_log':'frames/log.jsonl','reconstructed':rec['reconstructed'],
 'images':{**exp['images'],'review/underside.png':struct.unpack('>II',Path('review/underside.png').read_bytes()[16:24])},'combined_frame':214,'filled_frame':219,
 'start_utc':stamp(started),'reported_utc':stamp(now),'wall_clock_seconds':elapsed,'wall_clock':wall,'heypcb_spend_usd':0.0,
 'cost_note':'No heyPCB or other paid layout service used. No separate model billing data available.',
 'visual_verdict':visual,'tool':tools,'tool_capabilities':'Created the entire board from the parked input, exported each design stage, filled copper, compared pad assignments, ran DRC and parity checks, rendered the assembly and cross-checked drill, placement and paste exports.',
 'limitations':limits,'manufacturing_notes':'Confirm six-layer 0.30/0.15 mm vias, the five filled and capped vias in U5.49, castellations and RF impedance. The secondary preflight uses a two-layer preset and cannot qualify this stack.'
}
Path('result.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
verdict='\n'.join(f'{i}. {v}' for i,v in enumerate(visual,1))
rf_rows='\n'.join(f"| {n} | {v['length_mm']:.4f} | {v['vias']} |" for n,v in m['rf'].items())
text=f"""# SOM-C1 · Placement and routing results

**315 initial connections resolved. KiCad 10.0.5 reported 0 unconnected items, 0 violations and 0 schematic parity differences.** A second check after refilling the zones gave the same result.

[KiCad board](out/c1.kicad_pcb) · [Project](out/c1.kicad_pro) · [DRC](drc.json) · [Refill check](review/refill-drc.json) · [Machine-readable results](result.json)

| Measurement | Result |
|---|---|
| Outline | 33 × 31 mm · 1,023 mm² · four straight Edge.Cuts segments |
| Stack | Six copper layers · JLC06161H-3313 · 1.6 mm nominal |
| Placement | 78 top footprints · 0 bottom footprints · 13 DNP options |
| Carrier | 56 half holes at 1.27 mm pitch · 14 per side · six underside GND lands |
| Closest courtyard to castellation | {m['min_castellation_keep_in_mm']:.3f} mm at C2, C3 and C32 · minimum 0.500 mm |
| Routing | {m['segments']} segments · {m['track_length_mm']:.4f} mm centerline total, excluding vias and fills |
| Through vias | {m['vias']} total · {m['ground_vias']} GND · 160 at 0.30/0.15 mm and 9 at 0.40/0.20 mm |
| Native DRC | 0 errors · 0 warnings · 0 exclusions · 0 parity differences |
| Decoupling | {m['decoupling_median_mm']:.3f} mm median over {m['decoupling_count']} supply capacitors · {m['decoupling_ground_via_median_mm']:.3f} mm median ground pad to nearest GND via |
| Wall clock | {wall} through reporting · last board frame at {rec['last_frame_s']:.1f} s |
| Cost | $0.00 heyPCB spend · no paid layout service · model billing unavailable |

## Visual verdict

{verdict}

[Top render](top3d.png) · [Underside](review/underside.png) · [Combined routing](combined.png) · [Filled composite](review/filled-combined.png) · [Assembly drawing](review/F.Fab.svg)

## RF and digital routing

All six RF50 nets use 0.199 mm traces on F.Cu, a nominal 0.150 mm clearance to coplanar copper and no signal vias. In1 ground was present at all {rf_samples:,} sample points across the trace widths, checked at intervals of at most 0.020 mm along each segment. Connector keepouts and component pads change the local geometry. The 50 Ω target still requires stack-specific verification.

| RF50 net | Copper length (mm) | Vias |
|---|---:|---:|
{rf_rows}

J1 and J10 connect directly to their ICs. The J2 series path through L4–L6 has {m['ble_main_copper_mm']:.4f} mm of routed copper. Three 0.820 mm shunt branches bring the 2.4 GHz total to {m['ble_all_copper_mm']:.4f} mm, excluding component spans. USB D+ and D− remain on F.Cu without vias at {m['usb']['MODEM_USB_DP']['length_mm']:.4f} and {m['usb']['MODEM_USB_DN']['length_mm']:.4f} mm, a {m['usb_skew_mm']:.4f} mm difference.

## Power and placement

[In1](review/In1.Cu.svg) and [In4](review/In4.Cu.svg) are continuous ground planes. [In2](review/In2.Cu.svg) distributes VIN and 1.8 V. The [front](review/F.Cu.svg) carries the RF paths, oscillators and local supply copper. [In3](review/In3.Cu.svg) and the [back](review/B.Cu.svg) handle the longer crossovers. Nine zones are filled.

The modem supply bank faces VIN contacts 6 and 7. The regulator sits next to C8 and L1 with a {m['buck_switch']['length_mm']:.4f} mm switch trace. The longest capacitor distance is 6.359 mm at the 100 µF reservoir C2. The median uses the power-pad center to the nearest same-net power-pin center on the associated IC. It includes bulk capacitance, the regulator output filter and both optional GNSS bypasses. SIM line filters, reset and RF matching parts are excluded. [Per-capacitor measurements](review/decoupling.csv)

## Review before fabrication

**Confirm the five filled and capped ground vias in U5 pad 49**, the 0.15 mm drills, castellations and controlled impedance with the six-layer fabricator. The secondary DFM preflight has a two-layer JLCPCB preset. Its via findings do not establish six-layer process capability. The [manufacturing review](review/process.md) explains the profile, BOM and drill-file findings. All 78 placement records, 225 plated holes and 403 paste flashes matched the saved board. The position and paste exports include the optional parts. No order was placed.

## Tools and recording

{tools} The parked input had no outline, traces or zones. The supplied project settings, 126 named nets, pad assignments and 56 contact mappings were preserved. {limits}

The [frame log](frames/log.jsonl) accompanies {rec['frames']} incremental KiCad SVG exports covering 40 placement and labeling steps, 174 routing steps and five pours. Free ground vias temporarily raise the open count before the pours connect them. The combined PNG uses [frame 214](frames/0214.svg) so that traces remain visible. [Frame 219](frames/0219.svg) shows the delivered fills.

Run the native check from the project package root.

```sh
kicad-cli pcb drc --severity-all --schematic-parity --format json --exit-code-violations -o drc.json out/c1.kicad_pcb
```
"""
Path('result.md').write_text(text)
print('Reports written',wall)
