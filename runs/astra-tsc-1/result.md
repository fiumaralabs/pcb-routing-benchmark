# SOM-C1 · tscircuit layout

**315 of 315 connections complete.** KiCad 10.0.5 found **0 unconnected items, 0 errors, 0 warnings and 0 schematic parity issues** on the saved [board](out/c1.kicad_pcb). The [all-severity DRC](drc.json) used the original project rules, including its five pre-existing ignored check categories.

[KiCad project](out/c1.kicad_pro) · [Top assembly](top3d.png) · [Combined routing](combined.png) · [Machine-readable results](result.json)

## Layout and checks

| Measure | Result |
|---|---|
| Outline | 33 × 31 mm on Edge.Cuts, 1,023 mm² |
| Stack | Six layers, 1.6 mm, JLC06161H-3313, original stackup retained |
| Parts and nets | 78 footprints on top including J20, none below, 126 named nets |
| Footprint parity | All 540 pad records checked, including the 441 electrical pads |
| Interface | 56 half-holes at 1.27 mm pitch, 14 per edge, six bottom GND lands |
| Closest castellation clearance | 0.501 mm to the R91 courtyard at pad 27, 0.676 mm to its copper pad |
| Tracks | 747 segments, 771.400 mm of planar centerline, 0.100 mm minimum width and clearance rule |
| Through vias | 166 total, 159 at 0.30/0.15 mm and 7 at 0.40/0.20 mm, pad/drill |
| Decoupling | 2.105 mm median over 23 assigned capacitor-to-IC pairs, 2.070 mm using the nearest IC pad on the same net |
| Recording | 293 [logged SVG frames](frames/log.jsonl), reconstructed from the accepted solver outputs |
| Run | Approximately 68 min 51 s including search, rendering, recording and replay. No heyPCB spend. Model and local compute costs were not metered. |

## Three observations from the renders

- The modem occupies the left half, with its capacitor bank in a straight row beside the castellations.
- The LTE, GNSS and BLE labels make the three launches easy to follow along the top. The optional GNSS and BLE sites show bare lands in the base assembly.
- The host and flash fit tightly on the right. Most of the visible layer changes cluster around the host, especially near Q1 and the flash bus.

## RF and power

All six RF50 nets use 0.199 mm F.Cu traces, a 0.150 mm class clearance and a surrounding ground pour over In1 GND. All 2,805 samples across the routed trace widths fell over filled In1 ground. The sample spacing was at most 0.020 mm along the traces, with five positions across each width. **50 Ω is the design target.** The layout has not undergone impedance measurement or an electromagnetic simulation.

| RF50 net | Main path, mm | Including shunts, mm | Vias |
|---|---:|---:|---:|
| LTE_ANT | 2.388 | 2.388 | 0 |
| GNSS_ANT | 1.350 | 1.350 | 0 |
| HOST_RF | 1.554 | 1.554 | 0 |
| RF_MATCH1 | 0.838 | 1.711 | 0 |
| RF_MATCH2 | 0.825 | 1.675 | 0 |
| BLE_UFL | 1.225 | 2.103 | 0 |

The BLE path through L4–L6 totals 4.442 mm of track, or 7.043 mm with the three shunt branches. These lengths exclude the distances inside the components. The two USB traces measure 13.760 and 13.988 mm, with one via each. The four crystal nets stay on top without vias.

In1 provides the RF reference. In2 carries VIN, In3 carries VDD_HOST_1V8, and In4, top and bottom have GND pours. Each inner pour has a single connected filled polygon. Some signal routes also use In2, In3 and In4. The modem has a 0.68 mm top feed from J20.7 to C2, a 0.44–0.50 mm capacitor bank and two plane drops at U3.42 and U3.43. U1's switch connection is 1.152 mm long and 0.32 mm wide. The longest [assigned bypass distance](decoupling.csv) is C22 to U3.24 at 6.96 mm. The distances use pad centers in the board plane.

## Manufacturing review

**Plan for filled and copper-capped vias.** The [via review](via-review.csv) lists 40 drills overlapping top lands, including seven thermal vias on the exposed pads of U5 and U8. Of the 40, 37 have their center inside a land. Three additional annuli overlap lands without the drill touching. Confirm the via process and castellation tolerances with the fabricator before release. The board has not been built or electrically tested.

## What the tools did

The installed tscircuit 0.0.3350 packer, `PackSolver2`, selected positions and rotations from net weights, package groups, priorities and courtyard constraints. Only J20 was fixed at the outset. The [packing records](packing.json) preserve the staged inputs and solver outputs.

A single routing pass left opens around the host and Q1. The flow needed a custom KiCad adapter, alternate routing orders, layer costs, grid settings and local supply groups. Tscircuit KRT produced 143 accepted jobs, FanoutSolver produced 35, and ViaStitchSolver produced 31. Four dense-pin searches used 0.080 or 0.085 mm raster clearance to compensate for grid rounding. Every accepted route had to pass a separate geometric check at the full project spacing and the final KiCad DRC. No project rule was lowered.

The adapter transferred entire automatic routes and the original pad definitions. Tscircuit's copper-pour solver supplied the ground masks for via stitching. KiCad refilled the six imported zone definitions and checked the result. A [fresh replay](replay-check.json) reproduced identical component, copper, zone and label geometry. See the [solver records](tscircuit.json), [audit](metrics.json) and [reproduction instructions](code/README.md).

The combined view shows all six trace layers before opaque fills. The 3D view uses the supplied model envelopes and DNP flags. The [recording](recording-check.json) reveals 78 placements, 209 routing jobs and six pours. Each log row is marked reconstructed. Times are elapsed seconds at SVG export, and the open counts come from KiCad connectivity on each intermediate board. The [last frame](frames/0293.svg) matches a fresh export of the filled board.
