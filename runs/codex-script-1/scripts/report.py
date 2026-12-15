import json,pathlib,time,datetime,hashlib
r=pathlib.Path(__file__).resolve().parents[1]
m=json.loads((r/'metrics.json').read_text());v=json.loads((r/'verification.json').read_text());rf=json.loads((r/'rf-reference.json').read_text())
frames=[json.loads(s) for s in (r/'frames/log.jsonl').read_text().splitlines()]
start=1796985332;now=time.time()
visual=[
'The modem occupies the left half, with the host and flash grouped on the right and the converter below the modem.',
'The three U.FL connectors have short surface RF routes; the castellated perimeter remains clear and the connector labels are readable.',
'The host escape and lower power region are dense; the layout is orderly, but its 275 vias and 21 via-in-pad sites increase fabrication complexity.'
]
limitations=[
'21 via-in-pad sites require filled, copper-capped vias: 13 host signal escapes and 8 ground thermal vias. Ordinary open vias are not an equivalent assembly process.',
'The specified 0.199 mm RF trace width and 0.150 mm clearance are implemented. Actual impedance, antenna matching, return loss, EMC, power integrity, and thermal performance have not been simulated or measured.',
'Supplied symbols, footprints, and approximate 3D models were retained; this run does not qualify their dimensions against component drawings.',
'USB copper lengths are 19.5777 mm and 20.1461 mm, with 0.5684 mm skew. Differential impedance has not been field-solved.',
'The autorouter optimization pass made no improvement. Its internal connectivity/clearance counts were unsuitable for the fixed-copper and plane representation; the saved board is validated by KiCad instead.',
'Model/API billing was not exposed, so total inference cost is unknown. No heyPCB service was used.'
]
result={
 'status':'complete','contestant':'codex-script-1',**m,
 'verification':v,'rf_reference_check':{'sample_spacing_max_mm':.025,'centerline_samples':sum(x['samples'] for x in rf.values()),'samples_without_In1_GND':sum(len(x['missing_reference']) for x in rf.values())},
 'rf_target':{'impedance_ohm':50,'track_width_mm':.199,'ground_clearance_mm':.150,'layer':'F.Cu','reference_layer':'In1.Cu','impedance_measured':False},
 'usb_length_skew_mm':round(abs(m['usb_lengths_mm']['/MODEM_USB_DP']-m['usb_lengths_mm']['/MODEM_USB_DN']),4),
 'initial_unrouted':frames[0]['unrouted'],
 'recording':{'frames':len(frames),'actual_frames':sum(not x.get('reconstructed',False) for x in frames),'reconstructed_frames':sum(x.get('reconstructed',False) for x in frames),'log':'frames/log.jsonl'},
 'started_at_utc':datetime.datetime.fromtimestamp(start,datetime.timezone.utc).isoformat(),
 'finished_at_utc':datetime.datetime.fromtimestamp(now,datetime.timezone.utc).isoformat(),'wall_clock_seconds':round(now-start,1),'wall_clock_minutes':round((now-start)/60,2),
 'cost':{'heyPCB_usd':0,'model_api_usd':None,'note':'Model billing unavailable; local KiCad and Freerouting used.'},
 'tools':{'placement':'Custom pcbnew scripts with packing, functional grouping, and DRC-driven refinements.','routing':'Scripted RF, oscillator, power, USB and escape routing; Freerouting 2.6.0 for remaining signals.','verification':'KiCad CLI 10 DRC --severity-all --schematic-parity, independent pcbnew geometry/net checks, and rendered-image inspection.','limitations':limitations},
 'visual_verdict':visual,
 'render_note':'top3d.png shows all optional components fitted for placement review. Canonical board DNP flags are unchanged; top3d-base.png shows the supplied population variant. combined.png contains all six copper layers and the required overlay layers; renders/routing.png removes pours for route inspection.',
 'deliverables':{'board':'out/c1.kicad_pcb','project':'out/c1.kicad_pro','schematic':'out/c1.kicad_sch','drc':'drc.json','combined':'combined.png','top3d':'top3d.png','base_population_3d':'top3d-base.png','routing_view':'renders/routing.png','metrics':'metrics.json','verification':'verification.json','rf_reference':'rf-reference.json','frames':'frames/log.jsonl'}
}
(r/'result.json').write_text(json.dumps(result,indent=2)+'\n')
rows=[('Unconnected / DRC errors / warnings / parity','0 / 0 / 0 / 0'),('Board','33 × 31 mm; 1,023 mm²; six copper layers'),('Placement','78 of 78 footprints on top'),('Castellation keep-in minimum','0.520 mm; J20 geometry, order and nets unchanged'),('Vias / via-in-pad',f"{m['vias']} / {m['via_in_pad_count']}"),('Track segments / total copper track length',f"{m['track_segments']} / {m['total_track_length_mm']:.3f} mm"),('Median decoupling distance',f"{m['decoupling_median_mm']:.4f} mm, pad-center to matching IC power pin"),('USB DP / DN / skew','19.5777 / 20.1461 / 0.5684 mm'),('Recording','394 SVG frames: 375 actual, 19 reconstructed'),('Wall-clock',f"{result['wall_clock_minutes']:.2f} minutes"),('heyPCB spend / model cost','$0 / unavailable')]
rfrows='\n'.join(f"| {name.split('/')[-1]} | {x['length_mm']:.4f} | 0 | 0.199 | F.Cu |" for name,x in sorted(m['rf'].items()))
text='''Completed the SOM-C1 placement and routing task. KiCad's full-severity DRC with schematic parity reports **zero unconnected items, errors, warnings, and parity differences**. The project rules are byte-identical to the supplied project; no violations were excluded.

| Metric | Result |
|---|---|
'''+ '\n'.join(f'| {a} | {b} |' for a,b in rows)+'''

| RF net | Track length (mm) | Vias | Width (mm) | Layer |
|---|---:|---:|---:|---|
'''+rfrows+'''

RF length is the sum of track-segment lengths, including matching-network branches. The 50 Ω target uses the requested 0.199 mm surface traces and 0.150 mm clearance. All 760 centerline samples, spaced at most 0.025 mm apart, have filled In1 ground underneath. This geometric check does not establish measured impedance.

In1 and In4 are ground reference layers without signal tracks. In3 carries separate VIN and VDD_HOST_1V8 pours; F.Cu, In2 and B.Cu carry signals. Ground stitching and RF fences connect the reference copper. Bulk input capacitors and the buck circuit sit below the modem; local bypass parts surround the host, flash, and GNSS device.

Visual verdict, after inspecting `top3d.png`, `combined.png`, and `renders/routing.png`:

'''+ '\n'.join(f'{i+1}. {s}' for i,s in enumerate(visual))+'''

The work used pcbnew scripts for functional placement, critical routing, power fanout, ground stitching and zone fills. Freerouting completed the remaining signals. Import handling restored fixed copper omitted from the SES output, and stricter router clearance accommodated the project's drill-to-copper rule. A final optimization trial did not improve the board and was discarded. KiCad CLI supplied the final DRC and renders; no KiCad GUI was used.

Manufacturing and tool limitations:

'''+ '\n'.join(f'- {s}' for s in limitations)+'''

`top3d.png` is a fully populated preview, including optional GNSS/BLE parts. `top3d-base.png` uses the original DNP flags, which remain unchanged in the deliverable board. The supplied models are approximate envelopes. The combined six-layer export is dominated by solid ground copper; `renders/routing.png` provides a separate view with pours removed for inspection only.

Open [out/c1.kicad_pro](out/c1.kicad_pro) with its adjacent board and schematic sheets. Local footprint/symbol libraries remain in `hardware/lib`, and the board's 3D models are copied into `out/models`. Full measurements, checks, and via-in-pad coordinates are in [result.json](result.json), [metrics.json](metrics.json), [verification.json](verification.json), and [rf-reference.json](rf-reference.json). The DRC evidence is [drc.json](drc.json). Recording metadata is [frames/log.jsonl](frames/log.jsonl); reconstructed frames are explicitly marked.

Board SHA-256: `'''+v['pcb_sha256']+'''`.
'''
(r/'result.md').write_text(text)
print(json.dumps({'status':result['status'],'wall_clock_minutes':result['wall_clock_minutes'],'frames':len(frames),'pcb_sha256':v['pcb_sha256']},indent=2))
