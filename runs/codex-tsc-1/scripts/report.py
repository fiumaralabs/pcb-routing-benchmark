import json, datetime, hashlib, collections
from pathlib import Path

root = Path.cwd()
metrics = json.loads(Path('metrics.json').read_text())
audit = json.loads(Path('audit.json').read_text())
frames = [json.loads(line) for line in Path('frames/log.jsonl').read_text().splitlines()]
started = datetime.datetime.fromtimestamp(Path('hardware').stat().st_birthtime, datetime.timezone.utc)
finished = datetime.datetime.now(datetime.timezone.utc)
verdict = [
    'The modem occupies the lower center, with host, GNSS and flash above it; the castellation ring is visibly clear of component bodies.',
    'The multilayer routing is dense and uses many vias; several power/decoupling parts remain far from their intended IC region.',
    'Reference labels overlap heavily, and the automatic ground fill retains islands and slivers; the layout passes electrical DRC but lacks manufacturing polish.'
]
limitations = [
    '130 DRC warnings remain: 65 silk_over_copper, 32 silk_overlap, 23 isolated_copper, 9 copper_sliver and 1 silk_edge_clearance.',
    'Power nets have 0.5 mm nominal width, but the native router narrowed substantial portions to 0.1 mm. Current capacity, voltage drop and thermal performance were not validated.',
    'Some modem and GNSS supply capacitors are 18–21 mm from same-sheet IC power pins. The automatic packing objective does not enforce each capacitor’s intended IC association.',
    'RF geometry uses 0.199 mm top traces, approximately 0.155 mm pour clearance and an In1 GND reference. No electromagnetic impedance or RF performance simulation was performed.',
    'J2, J10 and U10 are marked DNP in the original input and appear as bare footprints in the 3D render. Their supplied models and complete PCB footprints are preserved.',
    "The packaged KiCad exporter failed with: Cannot find package 'polygon-clipping' from 'circuit-json-to-kicad/dist/index.js'. A pcbnew importer transferred only tscircuit-generated placements, routes, pours and stitching onto the original board.",
    'Native Pipeline 11 cleanup failed twice with: Pipeline 11 simplification introduced DRC errors (pcb_trace_error: 0 -> 3). Those outputs were rejected; the passing Pipeline 9 output is delivered.',
    'The native router did not provide usable intermediate routed boards through its output API. Routing and pour frames are marked reconstructed; placement frames use actual saved packer states.',
    'Per-net layer restrictions were not sufficient in the initial routing setup; RF was solved separately with a one-layer native autorouter pass and supplied as fixed input to the remaining automatic routing.'
]
result = {
    'status': 'completed', 'candidate': 'balanced8/five-ground1',
    'metrics': {**metrics, **audit, **json.loads(Path('logs/keepin-check.json').read_text())},
    'validation': {'command': 'kicad-cli pcb drc --severity-all --schematic-parity --format json -o drc.json out/c1.kicad_pcb', 'exit_code': 0, 'project_rules_unchanged': json.loads(Path('out/c1.kicad_pro').read_text()) == json.loads(Path('hardware/c1/c1.kicad_pro').read_text()), 'original_pad_geometry_and_nets_preserved': not metrics['footprint_geometry_errors'], 'j20': {'pad_count': 56, 'pitch_mm': 1.27, 'original_footprint_preserved': True}, 'in1_signal_tracks': metrics['tracks_by_layer'].get('In1.Cu', 0)},
    'method': {'placement': '@tscircuit/core SOLVERS.PackSolver2; only J20 fixed; bounded courtyard packing with castellation obstacles and automatic network-distance objective', 'routing': '@tscircuit/capacity-autorouter AutoroutingPipelineSolver (Pipeline 9); one-layer RF followed by five signal layers; physical In1 reserved for GND', 'ground': 'CopperPourPipelineSolver and SOLVERS.ViaStitchSolver; full In1/B.Cu pours and automatic RF-region F.Cu pours', 'conversion': 'pcbnew imports generated geometry into the original board, preserving footprints, pads, nets, six-layer stack and project rules', 'hand_placed_components': 0, 'hand_routed_tracks': 0, 'routing_vias': 198, 'ground_stitching_vias': 7, 'versions': {'tscircuit': '0.0.3350', '@tscircuit/core': '0.0.2531', '@tscircuit/capacity-autorouter': '0.0.1178', 'KiCad': '10.0.5'}},
    'recording': {'frames': len(frames), 'by_phase': dict(collections.Counter(f['phase'] for f in frames)), 'actual_placement_frames': sum(not f['reconstructed'] for f in frames), 'reconstructed_frames': sum(f['reconstructed'] for f in frames), 'final_unrouted': frames[-1]['unrouted'], 'log': 'frames/log.jsonl'},
    'timing': {'started_utc': started.isoformat(), 'finished_utc': finished.isoformat(), 'wall_clock_seconds': round((finished - started).total_seconds(), 3), 'start_basis': 'Birth time of the input hardware directory copied at the beginning of this run', 'selected_placement_seconds': json.loads(Path('attempts/balanced8/pack-output.json').read_text())['seconds'], 'selected_rf_routing_seconds': 0.317, 'selected_main_routing_seconds': 41.597},
    'cost': {'heyPCB_usd': 0, 'paid_external_pcb_services_usd': 0, 'model_usage_usd': None, 'note': 'Model usage cost is not exposed in this environment.'},
    'visual_verdict': verdict, 'renders_inspected': ['combined.png', 'top3d.png'], 'tool_limitations': limitations,
    'deliverables': ['out/c1.kicad_pcb', 'out/c1.kicad_pro', 'out/c1.kicad_sch', 'combined.png', 'top3d.png', 'drc.json', 'result.json', 'result.md', 'frames/log.jsonl'],
    'sha256': {name: hashlib.sha256(Path(name).read_bytes()).hexdigest() for name in ['out/c1.kicad_pcb', 'out/c1.kicad_pro', 'drc.json', 'combined.png', 'top3d.png']}
}
assert metrics['unconnected'] == metrics['drc_errors'] == metrics['schematic_parity'] == 0
assert metrics['footprints'] == metrics['top_footprints'] == 78
assert 150 <= len(frames) <= 400 and frames[-1]['unrouted'] == 0
Path('result.json').write_text(json.dumps(result, indent=2) + '\n')
rf_rows = '\n'.join(f"| {net} | {m['length_mm']:.4f} | {m['vias']} | 0.199 | F.Cu |" for net, m in metrics['rf'].items())
warning_rows = '\n'.join(f'- `{name}`: {count}' for name, count in metrics['warnings_by_type'].items())
limit_rows = '\n'.join('- ' + item for item in limitations[1:])
visual = '  \n'.join(verdict)
minutes = result['timing']['wall_clock_seconds'] / 60
report = f'''# SOM-C1 — tscircuit contest result

Completed with **0 unconnected items, 0 DRC errors and 0 schematic-parity issues**. The severity-all report contains **130 warnings**, detailed below.

[Board](out/c1.kicad_pcb) · [Project](out/c1.kicad_pro) · [DRC](drc.json) · [Top render](top3d.png) · [Combined render](combined.png) · [Machine-readable results](result.json)

| Measure | Result |
|---|---:|
| Board size / area | 33 × 31 mm / 1,023 mm² |
| Footprints / top footprints | 78 / 78 |
| Copper layers | 6 |
| Castellations | Original J20, 56 pads, 1.27 mm pitch |
| Minimum courtyard clearance from castellation inner edge | 0.500 mm |
| Vias | 205: 198 routed + 7 ground stitching |
| Via diameter / drill | 0.35 / 0.15 mm |
| Planar track length | 1,970.815 mm |
| Track segments | 3,748 |
| Unconnected / DRC errors / parity issues | 0 / 0 / 0 |
| DRC warnings | 130 |
| Same-sheet IC power-pin decoupling median | 4.8026 mm, 18 capacitor connections |
| Earlier nearest-net decoupling proxy | 3.2105 mm, 21 capacitor connections |
| Wall-clock, including attempts and deliverables | {minutes:.2f} minutes |
| heyPCB / external PCB service spend | $0 / $0 |

Model usage cost is unavailable. Track length excludes vertical via barrel length. Both decoupling measurements use pad centers and include DNP/bulk capacitors. The same-sheet measure selects pins explicitly typed power_in/power_out in the supplied netlist; it excludes passive-typed DEC pins and is not a unique intended-capacitor-to-IC assignment. Full per-capacitor data is in [audit.json](audit.json); the earlier net-name heuristic is retained in [metrics.json](metrics.json) for transparency. Modem and GNSS capacitors include poor 18–21 mm separations.

## RF

| Net | Length, mm | Vias | Width, mm | Layer |
|---|---:|---:|---:|---|
{rf_rows}

All six RF nets use F.Cu with zero vias. In1 is reserved for GND, with no signal tracks. Native pours use approximately 0.155 mm clearance around RF traces, close to the requested 0.150 mm; this is a geometric implementation of the requested stack, not a simulated impedance guarantee. The four host RF nets total {sum(m['length_mm'] for n,m in metrics['rf'].items() if n.startswith('/Host')):.4f} mm.

## Three-line visual verdict

{visual}

Both delivered renders were opened and visually inspected before writing this verdict.

## Automatic placement, routing and conversion

Only J20 was fixed. tscircuit’s `SOLVERS.PackSolver2` placed every other part using original courtyards, pad/net geometry, castellation keep-in obstacles, network-distance objectives and functional packing order. Several native packing configurations were evaluated; `balanced8` was selected over a passing alternative for fewer vias and better decoupling proximity.

The native capacity autorouter first solved the RF nets on one layer. Its resulting routes were supplied as fixed input to a second automatic pass for signal and ground connections across F.Cu, In2, In3, In4 and B.Cu. In1 remains the reference plane. tscircuit’s copper-pour and via-stitch solvers generated the ground copper. No other components were placed by coordinates, and no routes or copper were manually drawn or cleaned up.

The custom pcbnew importer transferred this generated geometry into the original board. It preserved the exact original footprint pad shapes, pin numbers, nets, project rules and six-layer stack. The project JSON matches the input project. Pad geometry checks found no differences. Original bottom-side via tenting is retained. The final board contains 26 top RF-region ground zones, one In1 ground zone and 11 bottom ground zones.

The selected RF pass took 0.317 seconds; the main autorouter took 41.597 seconds. Versions: tscircuit 0.0.3350, @tscircuit/core 0.0.2531, @tscircuit/capacity-autorouter 0.0.1178 and KiCad 10.0.5.

## Validation and remaining limitations

Final validation command, completed successfully:

```sh
kicad-cli pcb drc --severity-all --schematic-parity --format json -o drc.json out/c1.kicad_pcb
```

Warnings:

{warning_rows}

Tool capabilities and limitations:

{limit_rows}

The detailed width audit shows 38.9925 mm of VIN and 70.3133 mm of VDD_HOST_1V8 at 0.1 mm width. Passing DRC does not establish adequate supply-current performance. The tool achieved complete connectivity, exact imported pad geometry, compliant RF width/layer/via counts and legal electrical spacing; placement quality, power distribution and cosmetic cleanup remain weaker.

## Recording and provenance

`frames/` contains **167 SVGs**: 78 actual saved placement states, 86 reconstructed per-net route reveals and three reconstructed pour-layer reveals. Each was exported with the requested layers and SVG flags. All reconstructed entries are explicitly marked in [frames/log.jsonl](frames/log.jsonl). Final frame: 78 placed, 205 vias, zero unrouted.

The selected inputs and native outputs are retained under `attempts/balanced8/`: `pack-input.json`, `pack-output.json`, `placement.json`, `rf1/route-output.json`, `five-ground-input.json` and `five-ground1/`. Scripts are under `scripts/`, including the converter, metrics and frame recorder. The board and project hashes are recorded in `result.json`.

To re-import the saved native output without re-running optimization:

```sh
/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 scripts/convert.py balanced8 attempts/balanced8/five-ground1/route-output-physical.json out/c1.kicad_pcb attempts/balanced8/five-ground1/copper.circuit.json 2> logs/reimport.stderr.log
```

All long-running jobs were completed in foreground sessions. No KiCad GUI, paid PCB service, old board placement/routing or other contestant work was used.
'''
Path('result.md').write_text(report)
print(json.dumps({'status': 'completed', 'wall_clock_minutes': round(minutes, 2), 'frames': len(frames), 'errors': 0, 'warnings': 130}))
