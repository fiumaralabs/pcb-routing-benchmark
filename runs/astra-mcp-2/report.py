from pathlib import Path
import time, json, hashlib, collections
def data(path):return json.loads(Path(path).read_text())
m=data('inspect/measurements.json')
drc=data('drc.json')
base=data('logs/base.json')
check=data('inspect/refill-drc.json')
frames=[json.loads(line) for line in open('frames/log.jsonl')]
pcb=Path('out/c1.kicad_pcb')
def counts(r):
 return dict(errors=sum(v['severity']=='error' for v in r['violations']),warnings=sum(v['severity']=='warning' for v in r['violations']),violations=len(r['violations']),unconnected=len(r['unconnected_items']),schematic_parity=len(r['schematic_parity']))
assert not any(counts(drc).values()) and not any(counts(check).values())
rf=m['rf']
samples=sum(x['In1_checked'] for x in rf.values())
assert all(x['In1_uncovered']==0 and x['vias']==0 and x['layers']==['F.Cu'] and x['widths_mm']==[.199] for x in rf.values())
verdict=[
 'The modem fills the left half, with its VIN capacitors in a straight bank beside the supply pads.',
 'The three antenna labels are legible, and the optional GNSS and 2.4 GHz sites show as bare lands in the base assembly.',
 'The tightest routing is along the right side of the host, where the flash bus and UART pass the castellations.'
]
method='All edits used KiCad MCP on the SWIG backend. Batch placement, manually planned trace segments, through vias, solid copper pours, refills and silkscreen text all saved to the project. No autorouter or GUI was used.'
limits='The trace tool adds one segment per call. The board needed separate zone refills and independent checks. The RF50 dimensions are geometric targets. Field solving, matching, assembly yield and bench performance remain unverified.'
elapsed=round(time.time()-1797159907,1)
a=dict(status='complete',board=str(pcb),sha256=hashlib.sha256(pcb.read_bytes()).hexdigest(),kicad_version=drc['kicad_version'],outline_mm=[33,31],area_mm2=1023,stackup='JLC06161H-3313',thickness_mm=1.6,edge_pad_pitch_mm=1.27,castellations_per_side=14,placed=78,initial_unconnected=len(base['unconnected_items']),completion_percent=100,**counts(drc),drc=counts(drc),refill_drc=counts(check),**m, vias=m['via_count'],rf_gap_mm=0.15,rf_reference_samples=samples,frames=len(frames),frame_phases=collections.Counter(f['phase'] for f in frames),reconstructed=False,seconds_from_input_copy_to_report=elapsed,seconds_to_last_frame=frames[-1]['t'],heyPCB_usd=0,visual_verdict=verdict,method=method,limitations=limits,blocker=None)
Path('result.json').write_text(json.dumps(a,indent=2)+'\n')
rows='\n'.join('| '+n.rsplit('/',1)[1]+' | '+format(r['length_mm'],'.4f')+' | '+str(r['vias'])+' |' for n,r in sorted(rf.items()))
text=f"""# SOM-C1 placement and routing

**All 315 initial connections are resolved.** KiCad {a['kicad_version']} found 0 unconnected items, 0 errors, 0 warnings and 0 schematic parity differences. [The required check](drc.json) and [an independent zone refill with all track errors enabled](inspect/refill-drc.json) agree.

[KiCad board](out/c1.kicad_pcb) · [Combined plot](combined.png) · [Top render](top3d.png) · [Measurements](result.json) · [Recording](frames/log.jsonl)

## Visual verdict

1. {verdict[0]}
2. {verdict[1]}
3. {verdict[2]}

## Measured layout

| Check | Result |
|---|---|
| Outline | 33 × 31 mm rectangular Edge.Cuts, 1,023 mm² |
| Construction | JLC06161H-3313, 1.6 mm, six copper layers |
| Placement | 78 of 78 footprints on top, including J20 |
| Carrier | 56 half-holes at 1.27 mm pitch, 14 per side, plus 6 bottom GND lands |
| Closest courtyard to edge land | {m['min_courtyard_to_land_mm'][0]:.3f} mm, C32 to J20 pad 29, using bounding boxes |
| Tracks | {m['segments']} straight segments, {m['track_length_mm']:.2f} mm total excluding via barrels, 0.100 mm minimum width |
| Vias | {m['via_count']} through vias, {m['ground_vias']} on GND, all 0.30 mm with 0.15 mm drills |
| Pad clearance | No via rings overlap pads. The closest same-net ring is {m['via_to_pad_min_gap_mm'][0]:.3f} mm from a pad edge |
| USB | D+ and D− each {m['usb_mm']['/MODEM_USB_DP']:.4f} mm planar length, one transition each, paired on B.Cu over In4 |
| Decoupling | {m['decoupling_median_mm']:.3f} mm median, {m['decoupling_cap_count']} supply and regulator capacitors |
| Recording | {len(frames)} original SVGs, {a['frame_phases']['place']} placement, {a['frame_phases']['route']} routing and {a['frame_phases']['pour']} fill frames |
| Time and cost | {elapsed/60:.1f} minutes from input copy through report, $0 heyPCB spend |

The [bypass measurements](inspect/bypass.json) use pad 1 to the nearest IC pad on the same supply net, center to center. They include bulk and optional bypass parts and exclude signal filters, RF matching and reset capacitors. Shared rails can make the nearest pin different from the intended load. The [full location table](inspect/locations.csv) includes DNP sites.

## RF and power

All six RF50 nets use 0.199 mm F.Cu traces with a 0.150 mm ground-pour clearance. A read-only check sampled the centerline and both trace edges at intervals up to 0.025 mm. All {samples:,} samples fell over filled In1 GND. Lengths include the shunt branches of the 2.4 GHz network.

| Net | Copper length (mm) | Vias |
|---|---:|---:|
{rows}

The two VIN edge contacts feed the bypass bank and modem through top and In2 copper. The buck converter sits at the lower left with its sense trace returning from the output capacitor. In2 distributes 1.8 V and has a local VIN region and four signal nets. In1 and In4 are GND planes with no signal tracks. In3 carries the cross-board controls and a GND fill. The modem's ground stitching fits between its solder lands.

Individual copper plots are available for [F.Cu](inspect/F.Cu.png), [In1](inspect/In1.Cu.png), [In2](inspect/In2.Cu.png), [In3](inspect/In3.Cu.png), [In4](inspect/In4.Cu.png) and [B.Cu](inspect/B.Cu.png). The [via clearance check](inspect/via-gaps.json) lists the closest locations.

## Tool coverage and limits

{method} KiCad CLI produced the recording frames, 2D plot, 3D render and DRC reports. The composite uses a rasterized KiCad PDF. Read-only pcbnew checks covered footprint geometry, connectivity, pad clearances, track lengths and plane coverage. Every frame came from the board at that step. Before zone filling, isolated stitching vias can temporarily increase the recorded unrouted count.

{limits} The supplied 3D library uses simplified envelopes. The 13 DNP entries retain pads and routing. The supplied provisional modem footprint, the tight host fanout, drill and mask tolerances, and the castellated process warrant fabrication review before manufacture.
"""
Path('result.md').write_text(text)
print('Reports written',elapsed,'seconds',len(text),'characters')
