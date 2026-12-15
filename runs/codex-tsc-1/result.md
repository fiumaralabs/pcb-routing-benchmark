# SOM-C1 — tscircuit contest result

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
| Wall-clock, including attempts and deliverables | 40.61 minutes |
| heyPCB / external PCB service spend | $0 / $0 |

Model usage cost is unavailable. Track length excludes vertical via barrel length. Both decoupling measurements use pad centers and include DNP/bulk capacitors. The same-sheet measure selects pins explicitly typed power_in/power_out in the supplied netlist; it excludes passive-typed DEC pins and is not a unique intended-capacitor-to-IC assignment. Full per-capacitor data is in [audit.json](audit.json); the earlier net-name heuristic is retained in [metrics.json](metrics.json) for transparency. Modem and GNSS capacitors include poor 18–21 mm separations.

## RF

| Net | Length, mm | Vias | Width, mm | Layer |
|---|---:|---:|---:|---|
| /Modem and SIM/LTE_ANT | 4.1338 | 0 | 0.199 | F.Cu |
| /GNSS/GNSS_ANT | 2.8863 | 0 | 0.199 | F.Cu |
| /Host and flash/HOST_RF | 1.6125 | 0 | 0.199 | F.Cu |
| /Host and flash/RF_MATCH1 | 2.2540 | 0 | 0.199 | F.Cu |
| /Host and flash/RF_MATCH2 | 3.1515 | 0 | 0.199 | F.Cu |
| /Host and flash/BLE_UFL | 2.8481 | 0 | 0.199 | F.Cu |

All six RF nets use F.Cu with zero vias. In1 is reserved for GND, with no signal tracks. Native pours use approximately 0.155 mm clearance around RF traces, close to the requested 0.150 mm; this is a geometric implementation of the requested stack, not a simulated impedance guarantee. The four host RF nets total 9.8661 mm.

## Three-line visual verdict

The modem occupies the lower center, with host, GNSS and flash above it; the castellation ring is visibly clear of component bodies.  
The multilayer routing is dense and uses many vias; several power/decoupling parts remain far from their intended IC region.  
Reference labels overlap heavily, and the automatic ground fill retains islands and slivers; the layout passes electrical DRC but lacks manufacturing polish.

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

- `isolated_copper`: 23
- `silk_edge_clearance`: 1
- `silk_overlap`: 32
- `silk_over_copper`: 65
- `copper_sliver`: 9

Tool capabilities and limitations:

- Power nets have 0.5 mm nominal width, but the native router narrowed substantial portions to 0.1 mm. Current capacity, voltage drop and thermal performance were not validated.
- Some modem and GNSS supply capacitors are 18–21 mm from same-sheet IC power pins. The automatic packing objective does not enforce each capacitor’s intended IC association.
- RF geometry uses 0.199 mm top traces, approximately 0.155 mm pour clearance and an In1 GND reference. No electromagnetic impedance or RF performance simulation was performed.
- J2, J10 and U10 are marked DNP in the original input and appear as bare footprints in the 3D render. Their supplied models and complete PCB footprints are preserved.
- The packaged KiCad exporter failed with: Cannot find package 'polygon-clipping' from 'circuit-json-to-kicad/dist/index.js'. A pcbnew importer transferred only tscircuit-generated placements, routes, pours and stitching onto the original board.
- Native Pipeline 11 cleanup failed twice with: Pipeline 11 simplification introduced DRC errors (pcb_trace_error: 0 -> 3). Those outputs were rejected; the passing Pipeline 9 output is delivered.
- The native router did not provide usable intermediate routed boards through its output API. Routing and pour frames are marked reconstructed; placement frames use actual saved packer states.
- Per-net layer restrictions were not sufficient in the initial routing setup; RF was solved separately with a one-layer native autorouter pass and supplied as fixed input to the remaining automatic routing.

The detailed width audit shows 38.9925 mm of VIN and 70.3133 mm of VDD_HOST_1V8 at 0.1 mm width. Passing DRC does not establish adequate supply-current performance. The tool achieved complete connectivity, exact imported pad geometry, compliant RF width/layer/via counts and legal electrical spacing; placement quality, power distribution and cosmetic cleanup remain weaker.

## Recording and provenance

`frames/` contains **167 SVGs**: 78 actual saved placement states, 86 reconstructed per-net route reveals and three reconstructed pour-layer reveals. Each was exported with the requested layers and SVG flags. All reconstructed entries are explicitly marked in [frames/log.jsonl](frames/log.jsonl). Final frame: 78 placed, 205 vias, zero unrouted.

The selected inputs and native outputs are retained under `attempts/balanced8/`: `pack-input.json`, `pack-output.json`, `placement.json`, `rf1/route-output.json`, `five-ground-input.json` and `five-ground1/`. Scripts are under `scripts/`, including the converter, metrics and frame recorder. The board and project hashes are recorded in `result.json`.

To re-import the saved native output without re-running optimization:

```sh
/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 scripts/convert.py balanced8 attempts/balanced8/five-ground1/route-output-physical.json out/c1.kicad_pcb attempts/balanced8/five-ground1/copper.circuit.json 2> logs/reimport.stderr.log
```

All long-running jobs were completed in foreground sessions. No KiCad GUI, paid PCB service, old board placement/routing or other contestant work was used.
