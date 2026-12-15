# SOM-C1: tscircuit placement and routing (claudemax-tsc-2)

**Result: incomplete.** tscircuit placed all 78 parts legally. Its autorouter did not finish the board: 93 of the 315 ratsnest connections are still open, and DRC reports 29 errors, including 2 shorts.

## Numbers (`out/c1.kicad_pcb`, `drc.json`: kicad-cli 10.0.5, `--severity-all --schematic-parity`)

| Metric | Value |
|---|---|
| Unconnected | **93** (315 at start) |
| DRC errors | **29**: 27 `clearance`, 2 `shorting_items` |
| DRC warnings | 64: 41 silk_over_copper, 18 silk_overlap, 3 isolated_copper, 1 silk_edge, 1 hole_to_hole |
| Schematic parity | **0** |
| Board | 33.0 × 31.0 mm (1023 mm²), 6 layers, Edge.Cuts outline from tscircuit |
| Footprints | 78, all on top. J20 at the board centre, rotation 0 |
| Castellation keep-in | Closest courtyard to a castellation pad is 0.527 mm (0.5 mm required) |
| Vias / tracks | 61 vias (0.35/0.15 mm). 565 segments, 222.7 mm |
| Planes / pours | In1 GND (solid), In3 VIN, In4 VDD_HOST_1V8, GND pours on F.Cu and B.Cu |
| RF50 nets (all 0.199 mm) | LTE_ANT 18.3 mm, 0 vias. GNSS_ANT 12.3 mm, **2 vias**. HOST_RF 3.7, RF_MATCH1 2.7, RF_MATCH2 2.9, BLE_UFL 8.0 mm, 0 vias each |
| Decoupling (cap pad to nearest IC pin on the same net, median of 24) | 5.27 mm |
| Wall-clock / cost | About 2 h 22 min (12:23 to 14:45). $0: no heyPCB, everything ran locally |

### Alternative: whole-board run (not delivered)

`work/alt_a8/` holds the one kind of run that finished: a single-stage route (no stages) on placement pL (pack gap 0.05 mm), with the same planes and pours. It took 35 minutes. Its numbers are in `alt_a8/summary.json` and `alt_a8/drc.json`:

| Metric | Value |
|---|---|
| Unconnected | 3 |
| Schematic parity | 0 |
| DRC errors | **1324**: 200 shorts, 499 clearance, 202 solder-mask bridges, 199 hole clearance, 182 keepout, 30 edge clearance, 12 crossing tracks |
| Copper | 12 273 segments, 2.7 m of track, 666 vias |
| RF | Necked down to 0.1 mm, with 4–6 vias on the LTE, GNSS, BLE and HOST_RF nets |

It is "connected" only in the ratsnest sense. For example, SIM1_IO runs through C8's GND pad, and traces cross U3's pads. It does not implement the netlist, so I delivered the stricter partial route above. If you rank purely on completion, this file is there to score.

## Visual verdict (from `combined.png` and `top3d.png`)

1. Placement is plausible at module level. U3 sits top-left with its VIN pins next to pads 6/7, U5 and U8 sit along the bottom and right near their carrier pins, and the BLE match chain is tight (2–3 mm). The weak spots: J1 is 17.6 mm from the LTE pin, the VIN bulk caps are 5–20 mm from U3, and the buck converter is split, with L1 far from U1.
2. Routing is clearly unfinished. The RF lines, the U5 local DC/DC, crystal and reset nets, and the VDD/VIN plane drops are routed. Most carrier, modem-UART and SIM nets are still ratsnest. GND reaches the In1 plane only through the top and bottom pours and the castellations.
3. This is not manufacturable as delivered: it has 93 open connections and 2 router-made shorts (HOST_DCC against a VDD via and against a DECA via). The pour notches at the castellations and the crowded silkscreen also look rough.

## Method (all placement and copper from tscircuit)

- **Circuit:** `work/c1.tsx` is built from `work/board.json` (a pcbnew dump of the input board). Each footprint becomes a `<chip>` with the real pad centres and sizes (round-rect pads modelled as rects, L1's custom pads as their bounding box), its real F.CrtYd as `<courtyardrect>`, and the U.FL rule area as `<keepout>`s. All 86 nets are included. Unconnected pads get dummy nets so the router treats them as obstacles.
- **J20:** pinned at (0, 0). Each castellation is modelled as a 1.0 × 1.5 mm land on every layer, covering the in-board half of the pad plus the 0.5 mm keep-in, so traces end inside the real pad and parts stay out of the keep-in.
  - J20 sits on tscircuit's "bottom" layer with pre-mirrored pads, and carries an unconnected off-board marker pad. Both are workarounds for packer behaviour (listed below). Neither ends up in KiCad: the real J20 footprint is placed at the centre, and its pads were checked to coincide with the routed lands.
- **Placement:** `<group pcbPack>` (PackSolver2) with a 0.15 mm gap, bounds set to the 30 × 28 mm keep-in, and the default largest-first order. Parts with equal pad counts follow my priority list: ICs, connectors, bulk caps, decaps, RF match, pull-ups. PackSolver2's hard-coded 300 k iteration limit was raised through a `step()` wrapper; the algorithm is unchanged.
- **Routing:** capacity-autorouter pipeline 9, run locally on 6 layers. In1, In3 and In4 are unbroken pours (GND, VIN, VDD). Vias are 0.35/0.15 mm, a size that guarantees the 0.2 mm hole clearance at 0.1 mm spacing. Default traces are 0.1 mm, power nets 0.2 mm, via-in-pad is allowed. Routing ran in `<autoroutingphase>` stages: RF (0.199 mm min width, 0.15 mm pad clearance), U5 local nets, VDD, VIN, then power leftovers, flash, GNSS, carrier, UART, SIM, and finally GND. The delivered run finished stages 1–4 (RF, U5 local, VDD drops, VIN drops) and failed in stage 5 (U1_SW, MODEM_IO_1V8, SIM VOUTs). Core then drops that stage and everything after it.
- **Export and import:** `circuit-json-to-kicad` → `tscircuit_export.kicad_pcb` → `work/import_to_kicad.py`. The import fits each footprint to its exported pads and checks that every pad lands exactly. It copies tracks, vias, pour zones and Edge.Cuts. KiCad then fills the zones from tscircuit's zone definitions. pcbnew did not move any part or add or edit any copper.
- **Frames:** 229 frames in `frames/`, all `"reconstructed": true`, because tscircuit only returns a final board. Placement frames follow PackSolver2's real pack order; routing frames follow the router's output order.

## What tscircuit could and couldn't do

**Could:**
- Automatic, connectivity-aware packing that respects courtyards and the keep-in.
- Local 6-layer routing with plane drops, keepouts and per-net or per-stage widths.
- A KiCad export that imports cleanly. All 0.199 mm RF lines were routed on the top layer except GNSS_ANT, which got 2 vias because the router ignored `maxViaCount`.

**Couldn't: finish the route.** 212 router runs across 15 placements and about 20 stage orders and settings all failed somewhere:
- *Whole-board runs* mostly threw: `repair04 merge rejected a new via in the boundary collar`, `CK ran out of iterations`, `HyperGraphSectionOptimizer ran out of iterations`, `B01 failed: No path found for <net>`. Of the last ten (with power planes), two finished after 35 minutes with about 1300 DRC errors (the alternative above), two stalled in `pipeline9JointDrcRepairSolver` and were stopped, and the rest were stopped earlier to free CPU.
- *Staged runs:* core discards the failing stage and every stage after it. Later stages also treat earlier traces as re-routable "preloaded traces". That is how the pour-net via drops landed on existing traces (the 2 shorts here, and 26 in a GND-first variant).
- *Saved `pcbTracePaths`* can't be exported for pour or multi-pin nets ("Saved routes must connect to a PCB port"), so finished stages could not be carried into the next run.

**Other tool limits found (exact):**
- `packOrderStrategy` `first_to_last` is ignored: the queue is sorted by ascending pad count. `largest_to_smallest` sorts by pad count, not area.
- A pinned part on the same side becomes one bounding-box obstacle, which made the J20 ring block the whole board. On the opposite side it becomes a zero-size collision point at its centre, which forbids any part from covering the board centre.
- Without obstacles, placement bounds alone give "No valid candidates found".
- Keepouts are sized before packing rotates the part, so rectangular keepouts are wrong on rotated parts. I used square tiles instead.
- Copper-pour cleanup crashes with `Data has items with NaN coordinates` (findFloatingCopper). The run was caught and exported, and KiCad filled the pours.
- `circuit-json-to-kicad` needs `polygon-clipping`, which was missing from the provided install. I installed it into `work/node_modules` only.
