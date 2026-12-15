"""Write the two contest summaries from the measured board, DRC and recording."""
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter
import json,time,hashlib,os
def read(p):return json.loads(Path(p).read_text())
g=read('review/geometry.json')
drc=read('drc.json')
first=read('prep-drc.json')
erc=sum(len(p['violations']) for p in read('logs/erc.json')['sheets'])
assert erc==0
log=[json.loads(line) for line in Path('frames/log.jsonl').read_text().splitlines()]
now=time.time()
start=Path('.').stat().st_birthtime
t0=float(Path('scripts/data/start.time').read_text())
seconds=round(now-start)
assert 0<seconds<10800 and len(log)==207
assert g['board_sha256']==hashlib.sha256(Path('out/c1.kicad_pcb').read_bytes()).hexdigest()
utc=lambda t:datetime.fromtimestamp(t,timezone.utc).isoformat(timespec='seconds')
fmt=lambda n:f'{n//3600:d} h {n//60%60:02} min {n%60:02} s'
verdict=[
 'The modem fills the left half, with its capacitor bank in a straight column beside the VIN pins.',
 'The LTE and GNSS feeds run straight to their sockets. The BLE inductors line up between U5 and J2.',
 'The narrow strip between U3 and U5 is the busiest area. The carrier numbers and port labels remain readable around it.'
]
methods=[
 'Started from the supplied parked board. Used KiCad 10 pcbnew Python for grouped placement, explicit straight and 45-degree routes, zones, via attributes and artwork.',
 'A local C++ path search suggested inner-layer routes. Final routing groups were refined in Python and checked with kicad-cli. Freerouting and heyPCB were unused.',
 'Reopened the delivery with pcbnew, correlated BOM, pads and placement, and measured filled polygon coverage with Shapely. Inspected KiCad plots, the base render and the optional full-population render.'
]
limits=[
 'The supplied RF50 dimensions are geometric targets. Field-solved impedance, antenna matching and signal and power integrity were not measured.',
 'The QFN escape has a wider local ground gap. Five U5 exposed-pad vias require fill and plating over the holes.',
 'Confirm the provisional U3 land pattern, manufacturer part numbers and population-specific stencil before any manufacturing release. Local 3D models are approximate.',
 'RateMyPCB used design scope without a named profile. Its JLCPCB preset covers two layers. Six-layer CAM approval, sourcing and physical qualification remain open.'
]
phase=Counter(x['phase'] for x in log)
n0=len(first['unconnected_items'])
rfmetrics={r['net']:{k:v for k,v in r.items() if k!='net'} for r in g['antenna_nets']}
ble=round(sum(r['length_mm'] for n,r in rfmetrics.items() if n not in ('LTE_ANT','GNSS_ANT')),5)
errors=sum(v['severity']=='error' for v in drc['violations'])
warn=sum(v['severity']=='warning' for v in drc['violations'])
assert n0==315 and not (drc['violations'] or drc['unconnected_items'] or drc['schematic_parity'])
result=dict(
 board='SOM-C1',status='complete',blocked=False,blocker=None,board_file='out/c1.kicad_pcb',project_file='out/c1.kicad_pro',board_sha256=g['board_sha256'],
 kicad_version=drc['kicad_version'],footprints=g['footprints'],top_footprints=78,bottom_footprints=0,base_fitted_components=64,dnp_footprints=len(g['dnp']),named_nets=g['named_nets'],numbered_pads=g['numbered_pads'],
 width_mm=33,height_mm=31,area_mm2=1023,outline='Edge.Cuts rectangle',layers=6,stackup='JLC06161H-3313',thickness_mm=1.6,
 carrier=dict(footprint='J20 fiumaralabs:SOM_C1_CarrierPads_56',castellations=56,pitch_mm=1.27,drill_mm=.65,per_side=14,bottom_ground_lands=6,all_pin_assignments_match=True,min_courtyard_to_pad_inner_edge_mm=g['min_edge_margin_mm'],limiting_courtyard='J10'),
 initial_unconnected=n0,unconnected=0,completion_percent=100,errors=errors,warnings=warn,violations=len(drc['violations']),schematic_parity=0,erc_violations=erc,drc_exclusions=0,design_rules_unchanged=True,independent_zone_refill_zero_findings=True,
 drc_command='kicad-cli pcb drc --severity-all --schematic-parity --format json -o drc.json out/c1.kicad_pcb',
 track_segments=g['track_segments'],track_length_mm=g['track_length_mm'],track_length_by_layer_mm=g['track_lengths_by_layer_mm'],minimum_track_mm=g['min_track_mm'],project_minimum_clearance_mm=.1,
 vias=g['vias'],via_counts=g['vias_by_function'],via_sizes=[dict(diameter_mm=.3,drill_mm=.15,count=g['via_sizes_mm']['(0.3, 0.15)']),dict(diameter_mm=.4,drill_mm=.2,count=g['via_sizes_mm']['(0.4, 0.2)'])],
 filled_capped_vias_in_pad=g['via_in_pad_filled_capped'],filled_zones=g['filled_copper_zones'],pour_keepouts=g['rule_areas'],
 rf_vias=0,rf_total_track_length_mm=g['rf_total_mm'],rf_target_ohm=50,rf_nominal_gap_mm=.15,rf_reference='In1.Cu GND',rf_nets=rfmetrics,ble_total_including_shunts_mm=ble,usb_track_length_mm=g['usb_track_lengths_mm'],usb_skew_mm=0,usb_vias_per_signal=1,
 decoupling_median_mm=g['decoupling_median_mm'],decoupling_count=g['decoupling_count'],decoupling_method='Euclidean distance from supply pad center to assigned IC pin center. Includes bulk, output, filter and optional GNSS capacitors. See review/decoupling.csv.',
 frames=len(log),recording=dict(log='frames/log.jsonl',phase_counts=dict(phase),reconstructed_frames=sum(r.get('reconstructed',False) for r in log),captured_live='0001-0035',reconstructed='0036-0207',timestamp_basis='Seconds from local recording timer, including design work between capture batches',timer_start_utc=utc(t0),final_frame_t=log[-1]['t']),
 wall_clock_seconds=seconds,wall_clock=fmt(seconds),timing_basis='Elapsed from creation of contest working directory through results generation, including setup and review',start_utc=utc(start),results_utc=utc(now),heypcb_spend_usd=0,heypcb_limit_usd=5,other_model_cost_usd=None,
 visual_verdict=verdict,tools_and_methods=methods,limitations=limits,
 render_notes='combined.png is a color-keyed view of all routed layers before plane fills. top3d.png is the original population. review/all-options.png enables optional parts in a separate visualization only.',
 files=dict(drc='drc.json',refill='logs/drc-refilled.json',composite='combined.png',render='top3d.png',metrics='review/geometry.json',review='review/README.md',frame_log='frames/log.jsonl',fill_and_cap='review/fill-and-cap.csv')
)
Path('result.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
table='\n'.join(f"| {n} | {r['length_mm']:.4f} | {r['minimum_top_pour_distance_mm']:.4f} |" for n,r in rfmetrics.items())
visual='\n'.join(f'{i}. {v}' for i,v in enumerate(verdict,1))
md=f"""# SOM-C1 · Placement and routing result

**315 initial connections, 0 remaining.** KiCad {drc['kicad_version']} found **0 errors, 0 warnings and 0 schematic parity differences** on the saved board and after an independent zone refill. The [schematic ERC](logs/erc.json) also returned zero violations. The supplied project settings and schematic sheets are unchanged. No DRC exclusions were added.

[Board](out/c1.kicad_pcb) · [Project](out/c1.kicad_pro) · [Copper](combined.png) · [Top render](top3d.png) · [All options](review/all-options.png) · [DRC](drc.json) · [Refill check](logs/drc-refilled.json) · [Measurements](result.json)

## Visual verdict

{visual}

## Measured from the saved board

| Measure | Result |
|---|---|
| Outline | 33 × 31 mm on Edge.Cuts, 1,023 mm² |
| Stack | JLC06161H-3313, six copper layers, 1.6 mm |
| Placement | 78 top, 0 bottom, 126 named nets, 441 numbered pads |
| Carrier | Original J20, 56 plated half-holes at 1.27 mm pitch, 14 per side, plus six bottom GND lands. [All 56 nets verified](review/carrier.csv) |
| Minimum keep-in | {g['min_edge_margin_mm']:.3f} mm from the pad inner edge to J10’s courtyard. Requirement ≥ 0.500 mm |
| Track length | {g['track_length_mm']:.3f} mm in {g['track_segments']} segments, excluding via barrels and pours. [Per net](review/nets.csv) |
| Routing layers | F.Cu 318.304 mm, In3.Cu 165.911 mm, In4.Cu 249.210 mm. No B.Cu tracks |
| Vias | 160 through vias. 88 GND, 23 power, 49 signal. [151 at 0.30/0.15 mm and 9 at 0.40/0.20 mm](review/drills.txt) |
| Copper | Nine filled zones and six local pour keepouts. Minimum track 0.100 mm, project minimum clearance 0.100 mm |
| USB | D+ and D− each {g['usb_track_lengths_mm']['MODEM_USB_DP']:.6f} mm with one via per leg. In4.Cu runs above B.Cu ground |
| Decoupling | Median **{g['decoupling_median_mm']:.3f} mm** across {g['decoupling_count']} assigned capacitor-to-pin pairs. [Full distance table](review/decoupling.csv) |
| Time and cost | {fmt(seconds)} from workdir creation through result generation. heyPCB **$0.00** of $5.00. Model billing unavailable |

The decoupling measurement runs from the supply pad center to its assigned IC pin center. It includes bulk, filter, output and optional GNSS parts. The largest distance is 5.451 mm for host bulk capacitor C30. C31–C34 provide local bypassing at the host.

## RF and power

All six RF50 nets use **0.199 mm F.Cu, zero vias**, and filled In1.Cu ground beneath the full trace width. The nominal coplanar clearance is 0.150 mm. The QFN breakout has a wider local gap. The following [measurements](review/rf.csv) include shunt branches and omit component bodies.

| Net | Track length (mm) | Minimum distance to top GND pour (mm) |
|---|---:|---:|
{table}

The BLE network totals {ble:.4f} mm including branches. The six RF nets total {g['rf_total_mm']:.4f} mm. C40 returns on top through U5 pin 32 to pad 49. C41 has an isolated through via to B.Cu ground. The matching network and 50 Ω target still need physical validation.

The west-side VIN bus feeds both modem power contacts and the capacitor bank. In2.Cu distributes VIN and 1.8 V in separate regions. U1, L1, C8 and C9 stay together below the modem, with a separate feedback connection to the output capacitor. The bottom has ground copper, the J20 lands and tented or capped via sites. Only J20 appears in the bottom mask.

## Method and recording

{methods[0]} {methods[1]} {methods[2]}

[207 SVG frames](frames/log.jsonl) cover 37 placement stages, 162 routing groups and eight pours. Frames 0001–0035 were captured during placement. Frames 0036–0207 replay the final adjustments, routes and pours and carry `reconstructed: true`. Timestamps record actual export times relative to the recording timer. Unrouted counts can rise as ground vias are added before filling. The [last frame](frames/0207.svg) has zero unrouted items.

The combined plot hides pours to show the inner routes. The [individual layer plots](review/README.md) include all fills. The top render follows the BOM’s 13 DNP flags. A separate preview shows all options. Stock KiCad connector and crystal models improve the preview. The local package models remain approximate.

## Before fabrication

- **Confirm U3’s provisional land pattern** against the actual modem revision. Confirm the selected stack, half-holes, impedance and [five filled, plated-over ground vias in U5 pad 49](review/fill-and-cap.csv).
- Resolve exact manufacturer part numbers and select the base or optional assembly before generating procurement and stencil files. J20 is carrier copper. The base assembly fits 64 parts.
- [8/10 — Confirm the provisional modem footprint](review/report.html) is a separate engineering review. RateMyPCB’s JLCPCB profile is two-layer, so the review used design scope without a fabricator profile. Hardware performance, source availability and CAM sign-off remain open. No manufacturing approval or order was issued.

The requested layout and recording are complete. No blocking tool error remains.
"""
Path('result.md').write_text(md)
print('Results generated',fmt(seconds),result['board_sha256'])
