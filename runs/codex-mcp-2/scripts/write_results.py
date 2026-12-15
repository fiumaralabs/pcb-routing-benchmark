import json,pathlib,datetime,hashlib,collections
root=pathlib.Path('.').resolve();m=json.load(open('logs/metrics-final.json'));a=json.load(open('logs/final-audit.json'));d=json.load(open('drc.json'));refs=json.load(open('logs/rf-reference-full-width.json'));keep=json.load(open('logs/keepin-final.json'));frames=[json.loads(s) for s in open('frames/log.jsonl')]
start=datetime.datetime.fromisoformat('2026-12-11T11:30:30+00:00');end=datetime.datetime.now(datetime.timezone.utc);elapsed=(end-start).total_seconds()
verdict=[
'The modem occupies the upper-left area; host, flash, GNSS, and power blocks are separated, with component bodies clear of the castellations.',
'The RF routes are short and stay on top; the layer views show continuous inner ground planes and dense host escapes concentrated on the right.',
'The silkscreen is sparse and readable. Blank GNSS and 2.4 GHz component positions in the 3D view reflect the original DNP flags; their footprints and routes remain present.'
]
limitations=[
'The initially connected KiCad MCP transport returned "Transport closed". The supplied server was run locally with the MCP SDK stdio client; its board-edit tools performed every board change.',
'The local copy changed only the server logging destination so logs stayed inside this workdir. Missing Python dependencies were installed into mcp-deps. No KiCad GUI was opened.',
'Raw route_trace does not avoid obstacles. Critical nets and host escapes required explicit geometric planning, repeated DRC, and local fixes around three Freerouting runs.',
'The server emitted a nonfatal warm-up assertion: ./src/common/stdpbase.cpp(59): assert ""traits"" failed in Get(): create wxApp before calling this. Warm-up then succeeded with pcbnew 10.0.5.',
'Two concurrent frame exports shared 0142.svg. The surviving capture is reused for those two entries, both marked reconstructed, and the sequence was reindexed. The original log is preserved.',
'The 50-ohm RF claim is nominal geometry from the supplied stack and RF50 class, not an EM simulation or physical measurement. USB traces are nearly equal length but were not field-solved as a differential pair. No thermal, PDN, or physical assembly validation was performed.',
'The schematic DNP flags were preserved. KiCad omits those models from the default 3D render; all 78 footprints are present and routed in the board.'
]
r={
 'status':'complete','contestant':'codex-mcp-2','board':'out/c1.kicad_pcb','project':'out/c1.kicad_pro',
 'unconnected':len(d['unconnected_items']),'drc_errors':sum(v['severity']=='error' for v in d['violations']),'drc_warnings':sum(v['severity']=='warning' for v in d['violations']),'schematic_parity':len(d['schematic_parity']),
 'drc_command':'kicad-cli pcb drc --severity-all --schematic-parity --format json -o drc.json out/c1.kicad_pcb','kicad_version':d['kicad_version'],
 'board_width_mm':m['board_width_mm'],'board_height_mm':m['board_height_mm'],'area_mm2':m['area_mm2'],'copper_layers':m['copper_layers'],'footprints':m['footprints'],'bottom_footprints':m['bottom_footprints'],
 'castellated_pads':a['j20_castellated_pad_count'],'j20_total_pads':a['j20_total_pad_count'],'initial_unrouted':315,
 'track_segments':m['tracks'],'track_length_mm':m['track_length_mm'],'vias':m['vias'],'ground_vias':a['via_net_counts']['GND'],'via_drill_histogram_mm':m['via_drill_histogram'],'zones':m['zones'],
 'rf':m['rf'],'rf_gap_mm':.150,'rf_reference_check':refs,'decoupling_median_mm':m['decoupling_median_mm'],'decoupling_measurement':'Euclidean pad-center distance from each listed capacitor supply pad to the nearest same-net pin on its associated IC; 23 capacitors, including preserved DNP options.','decoupling':m['decoupling'],
 'design_audit':a,'castellation_keepin_check':keep,'original_ignored_drc_checks':d['ignored_checks'],'drc_exclusions':[],
 'started_at':start.isoformat(),'finished_at':end.isoformat(),'elapsed_seconds':round(elapsed,1),'elapsed_minutes':round(elapsed/60,2),'time_limit_minutes':180,'heypcb_spend_usd':0,'model_cost_usd':None,'cost_note':'No heyPCB or other paid routing service used. Model billing was not available to the agent.',
 'frame_count':len(frames),'reconstructed_frame_count':sum(x.get('reconstructed',False) for x in frames),'frames_log':'frames/log.jsonl','mcp_tool_calls':len(open('logs/tool-calls.jsonl').readlines()),
 'render_reviewed':['combined.png','top3d.png'],'visual_verdict':verdict,'tool_capabilities':['Footprint placement and text changes','Board outline and silkscreen','Track and via creation/deletion','Ground and power zones and refill','Freerouting autoroute through MCP'],
 'tool_limitations_and_recovery':limitations,
 'artifacts':{'board':'out/c1.kicad_pcb','project':'out/c1.kicad_pro','combined':'combined.png','top3d':'top3d.png','drc':'drc.json','result':'result.json','report':'result.md','frames':'frames/','tool_log':'logs/tool-calls.jsonl','audit':'logs/final-audit.json'},
 'board_sha256':hashlib.sha256(pathlib.Path('out/c1.kicad_pcb').read_bytes()).hexdigest()
}
pathlib.Path('result.json').write_text(json.dumps(r,indent=2)+'\n')
rfrows='\n'.join(f"| {n} | {v['length_mm']:.5f} | 0.199 | F.Cu | {v['vias']} |" for n,v in m['rf'].items())
report=f'''Completed: **0 unconnected, 0 DRC errors, 0 warnings, and 0 schematic-parity mismatches** with KiCad {d['kicad_version']} and the original project rules.

[Board](out/c1.kicad_pcb) · [Project](out/c1.kicad_pro) · [DRC JSON](drc.json) · [Six-layer review image](combined.png) · [Top 3D render](top3d.png) · [Machine-readable results](result.json)

| Metric | Final value |
|---|---:|
| Outline | 33 × 31 mm |
| Board area | 1,023 mm² |
| Copper layers | 6 |
| Footprints, all top | 78 |
| Castellated edge pads | 56 at 1.27 mm pitch |
| Additional original J20 ground lands | 6 |
| Track segments | {m['tracks']} |
| Total track length | {m['track_length_mm']:.3f} mm |
| Vias | {m['vias']} ({a['via_net_counts']['GND']} ground) |
| Via drills | 186 × 0.15 mm; 17 × 0.20 mm |
| Zones | 5 |
| Decoupling distance, median | {m['decoupling_median_mm']:.4f} mm |
| Frames | {len(frames)}; 2 explicitly reconstructed |
| Elapsed time, including setup and recovery | {elapsed/60:.2f} minutes |
| heyPCB spend | $0.00 |

The modem is above the power/GNSS area, with the host at right and flash below it. RF and crystal nets were routed explicitly on top. Host escapes were staggered for the original hole-clearance rules. Freerouting completed the remaining signals in three runs, followed by local ground stitching and removal of unused stubs. In1 and In4 are ground planes; In3 carries host power with a small amount of signal routing. The F.Cu ground pour uses 0.150 mm clearance around the RF paths.

| RF net | Total trace length (mm) | Width (mm) | Layer | Vias |
|---|---:|---:|---|---:|
{rfrows}

RF lengths count all segments, including matching-network branches. The host RF chain totals {sum(v['length_mm'] for n,v in m['rf'].items() if n.startswith('/Host')):.5f} mm of copper across its four nets. A read-only check sampled centerlines and both trace edges at no more than 0.05 mm intervals: **1,065 of 1,065 samples have filled In1 ground underneath**. The requested 0.199/0.150 mm geometry is nominal 50 Ω; impedance was not simulated or measured.

The decoupling metric covers 23 supply-related capacitors and uses pad-center distance to the nearest same-net pin of the associated IC. The longest is C37 at 3.8974 mm; individual measurements are in result.json. The USB traces are 7.4885 and 7.4595 mm, with no vias, for 0.0290 mm length difference; their differential impedance was not field-solved. Both host crystal pairs are on F.Cu with no vias.

The final audit confirms unchanged J20 pad geometry, numbering, nets, and layers; unchanged stackup, design settings, and net classes; all 78 original references; unchanged pad nets and DNP flags; and no component-body overlap with the castellation keep-in expanded by 0.5 mm. There are no added DRC exclusions. The five checks already ignored in the input project remain unchanged: missing_courtyard, track_not_centered_on_via, tuning_profile_track_geometries, footprint_filters_mismatch, and footprint_type_mismatch.

Validation command:

```sh
kicad-cli pcb drc --severity-all --schematic-parity --format json -o drc.json out/c1.kicad_pcb
```

Visual verdict, after opening and inspecting both final PNGs:

1. {verdict[0]}
2. {verdict[1]}
3. {verdict[2]}

The supplied KiCad MCP tools performed every board mutation: placement, outline, routing, vias, zones, and text. KiCad CLI and read-only pcbnew scripts handled measurements, DRC, exports, and rendering. The MCP tools supported all required board operations, including their Freerouting integration. They did not supply obstacle avoidance for raw route_trace, an impedance solver, or physical validation.

The initially connected MCP server failed with the exact error **`Transport closed`**. Recovery used a local copy of the supplied server through its MCP SDK stdio interface. Only the server logging destination was changed, to keep writes in this workdir; missing Python dependencies were installed locally. The server also emitted the nonfatal warm-up assertion `./src/common/stdpbase.cpp(59): assert ""traits"" failed in Get(): create wxApp before calling this`, then initialized successfully. No KiCad GUI was opened. Calls are recorded in [logs/tool-calls.jsonl](logs/tool-calls.jsonl).

The frame sequence records placements, explicit routing steps, pours, and the saved final board from each autorouter run. Two concurrent exports used the same original filename; both affected entries reuse the surviving capture and carry `reconstructed: true` with an explanation. The repaired sequence is contiguous, and [the original frame log](logs/frames-log-before-reindex.jsonl) is retained. No unobserved autorouter iteration is presented as a captured board.

All work and deliverables are in this workdir. The source copy in hardware/c1 remains available for comparison. No paid routing service was used; model billing was unavailable. Thermal, PDN, fabrication, and physical RF validation remain outside this run.
'''
pathlib.Path('result.md').write_text(report)
print(json.dumps({'status':r['status'],'elapsed_minutes':r['elapsed_minutes'],'frames':r['frame_count'],'drc':[r['unconnected'],r['drc_errors'],r['drc_warnings'],r['schematic_parity']],'board_sha256':r['board_sha256']}))
