# fable-tsc-2 — SOM-C1 placed and routed with tscircuit

**Status: not "done" by rule 5.** The board is fully connected and parity-clean, but KiCad DRC still reports
**1 error** (a track 7 µm too close to the board edge). Everything below is for the frozen run `q5`
(`out/c1.kicad_pcb`, `drc.json`, `frames/`, `combined.png`, `top3d.png` all come from that one run).

## Numbers

| metric | value |
|---|---|
| Unconnected | **0** of 315 |
| DRC errors (`kicad-cli pcb drc --severity-all --schematic-parity`, KiCad 10.0.5) | **1** — `copper_edge_clearance` |
| DRC warnings | 76 (50 `silk_over_copper`, 25 `silk_overlap`, 1 `copper_sliver`) |
| Schematic parity | 0 |
| Board | 33.0 × 31.0 mm = 1023 mm² (original J20, not shrunk), rectangle on Edge.Cuts |
| Footprints | 78, all on top; bottom carries only the J20 lands |
| Layers | 6 (project stack-up untouched) |
| Vias | 190 (0.3 / 0.15 mm, all through) |
| Track length | 1843.9 mm in 4931 segments (F.Cu 702.5, In1 255.3, In2 215.8, In3 221.9, In4 218.2, B.Cu 230.1) |
| GND zones | F.Cu and In1.Cu (clearance 0.1 mm, min width 0.1 mm, solid pad connection) |
| RF50 nets | 20.19 mm total, 2 vias (table below) |
| Decoupling distance (21 caps, cap → its IC power pin) | median **3.04 mm**, max 4.82 mm (C3) |
| Frames | 225 SVG + `log.jsonl`, reconstructed reveal |
| Wall-clock | 8501 s (2 h 21 min) from `START_TIME` to the last write of `result.json` |
| Cost | $0 — everything ran locally, no heyPCB |

The one DRC error: `Board edge clearance violation (board setup constraints edge clearance 0.2500 mm; actual 0.2428 mm)`,
a 0.17 mm F.Cu segment of `/SIM1_DET_N` where it enters its castellated pad (J20 pad 16) on the bottom edge.

RF50 nets (requirement: no vias, 0.199 mm on F.Cu over In1 GND):

| net | vias | length mm | width mm | layers | ok? |
|---|---|---|---|---|---|
| LTE_ANT (U3 → J1) | 0 | 3.58 | 0.199 | F.Cu | yes |
| GNSS_ANT (U10 → J10) | 0 | 1.59 | 0.1 | F.Cu | width wrong |
| BLE_UFL (→ J2) | 0 | 9.00 | 0.1 | F.Cu | width wrong, longest |
| RF_MATCH1 | 0 | 1.81 | 0.199 | F.Cu | yes |
| RF_MATCH2 | 0 | 1.77 | 0.199 | F.Cu | yes |
| HOST_RF (U5 → match) | **2** | 2.44 | 0.1 | F.Cu + In2 | no: vias, width, leaves F.Cu |

The three nets that reach a U.FL connector have no vias; HOST_RF does. The gap to the F.Cu pour is the RF50 class
clearance (0.15 mm, DRC-clean). I did **not** verify that In1 is unbroken under each RF trace: the router put 255 mm of
signal tracks on In1, and the In1 GND zone fills as 6 separate islands, so it is a cut-up reference layer, not a plane.

## Visual verdict (after looking at `combined.png` and `top3d.png`)

1. **Placement reads as packed, not designed.** Modem U3 fills the right half with J1 tucked against its antenna corner,
   host U5 sits on the left edge under J2, flash U8 and GNSS U10 + J10 along the bottom — sensible RF adjacency, but the
   buck U1 (top-left) is 28.5 mm from its inductor L1 (bottom-right), and three corners of the board are empty.
2. **Routing is connected but ugly.** Any-angle tracks on all six layers cross the whole board, long pairs run
   left-to-right under the modem to the right-edge pads, a dense via cluster sits between U5 and the left castellations,
   and the F.Cu pour is shredded into slivers around U5; every non-RF track, power included, is 0.1 mm.
3. **Not ready to order.** Silkscreen references overlap in every dense area (75 silk warnings), parts are packed almost
   courtyard-to-courtyard (0.06 mm packer gap), power tracks are signal-width and one DRC error remains. A person would
   have to redo the power stage and re-route power before I would trust it.

(J2, J10 and U10 appear as bare pads in `top3d.png`: no body is drawn for them.)

## What tscircuit could do

- Pack all 77 free parts on top inside the castellation keep-in with no courtyard overlap (PackSolver2,
  `calculate-packing` 0.0.90), J20 pinned at its position; 0 parts outside the keep-in, 0 overlaps.
- Route all 315 connections on 6 layers with `capacity-autorouter` 0.0.1178 (`auto-local`) in 155 s, with through vias
  of the project's size, leaving nothing unrouted once the GND pours are filled.
- Keep the RF50 nets short (1.6–9.0 mm) and five of six on F.Cu without vias, given keepouts under the U.FL bodies.
- Reach 1 KiCad DRC error. The knob that did it was `minPadEdgeToPadEdgeClearance` = 0.14 mm: in this autorouter it is
  the via-to-copper clearance, and it removed ~117 `hole_clearance` errors (128 errors → single digits).

## What it could not do (exact errors)

- **0 DRC errors.** Best of about 95 pack+route runs is this one. Runs ranged from 1 to 730 errors; routing is
  deterministic for identical input but changes completely for any small change, so each setting is a lottery ticket.
- **Keep tracks off the board edge.** `minBoardEdgeClearance: 0.25` had no effect on the KiCad result. tscircuit's own
  check reports `Trace too close to board edge (Nmm < Nmm required, margin: Nmm)` 77 times for this run (mostly the
  intended castellated-pad connections).
- **Enforce "no vias" on RF nets.** `maxViaCount: 0` is only reported: `PCB trace uses 2 vias, exceeding the 0 maximum`.
- **Honour RF and power widths.** `Trace [.J10 > .pin1 to .U10 > .pin13] is routed thinner than requested (requested:
  0.199mm, actual: 0.1mm).` Power-class nets were routed at 0.1 mm too: VDD_HOST_1V8 129 mm, VIN 50 mm, and the buck
  switch node U1_SW 33.5 mm across four layers. Nothing in the board is wider than 0.199 mm.
- **Group parts by function.** The packer is connectivity-greedy: it put L1 28.5 mm from U1. Larger packer gaps
  (0.15, 0.2 mm) fail with `Unable to pack all PCB components within the layout bounds: No valid candidates found`; non-default
  packing strategies fail with `PackSolver2 ran out of iterations`.
- **A solid In1 ground plane.** An `unbroken` inner pour never finished within 420 s. Without it the router uses In1
  for signals (see above).
- **Keep vias off pads.** Earlier runs of this placement dropped an inner-layer change via (exported as a through via)
  inside a U.FL GND pad, shorting `/SIM1_VOUT` to GND. This run avoids it with all-layer keepouts under J10 and J1.
- Other dead ends: larger via pads (`minViaPadDiameter` 0.35/0.4) and an RF-first routing phase both produced shorts;
  `minPadEdgeToPadEdgeClearance` ≥ 0.15 produced 220–240 errors; fanout presets failed with `Fanout failed for C1, C2,
  … only 207 of 273 connections could escape to the breakout boundary`, `Dogbone fanout requires a two-dimensional pad
  grid` and `Fanout plane net "GND" maps to multiple layers ("inner1" and "top"); use fanoutPourNetMap to select one`;
  some runs died with `pcb_autorouting_error CK ran out of iterations (capacity-autorouter@0.0.1178)`.

## Things you should know before trusting the numbers

- **Zone settings decided completion.** tscircuit's two `copperpour`s (top, inner1) are converted to KiCad GND zones and
  refilled by KiCad. With zone clearance / min width 0.15 mm this same board has **2 unconnected** (J20 GND pads 5
  and 11); with 0.1 / 0.1 mm — the project minimum — it has 0. Those two module GND pins are therefore tied in only
  through narrow zone necks. J20's castellated GND pads get no tracks in this run (`j20gnd: false`); they rely on the zones.
- **Pack order was swept.** The order in which the packer consumes parts was passed through the solver's own
  `packFirst` input via the `solver:started` hook (core does not expose it as a prop). The order is built from five functional
  groups that I listed by hand from the schematic (modem, host + RF match, GNSS, flash, power; each IC first, then its
  connector, matching parts and capacitors). About 1100 pack-only runs over the permutations of those groups, two
  intra-group variants and the gap were scored automatically (RF airline, decoupling distance, signal MST) and the best
  order kept. No part was given coordinates; only J20 is pinned. Judge for yourself whether this counts as tscircuit's
  "own automatic packing": the positions are the packer's, the order it was fed is mine.
- **Keepouts.** The U.FL footprints' keepout areas are modelled as tscircuit keepouts (all six layers for J10 and J1,
  top only for J2), plus small keepouts along the board edge between castellated pads (`edgeKo`).
- **Footprint conversion.** Pads are generated from the input footprints; the importer asserts every tscircuit pad
  lands within 2 µm of the KiCad pad with the same number. L1's custom-shaped pads are modelled as their bounding
  rectangles. J20 is modelled as four pinned pad rows plus the bottom lands.
- **KiCad was used only to** import positions, rotations, tracks and vias from `circuit.json` onto the input board,
  draw the outline from `pcb_board`, create and fill the two zones, and run DRC, frames and renders.
- **Frames are reconstructed** (`"reconstructed": true`): tscircuit returns only the final board, so the reveal
  re-imports the final result with the first N parts in the packer's order (77 frames), then the first N traces in
  the autorouter's output order (146 frames), then the zone fill; `t` is spread over that run's measured 155 s.

## Files

`out/c1.kicad_pcb` (+ project files), `drc.json`, `combined.png`, `top3d.png`, `frames/` (+ `log.jsonl`),
`result.json`, `result.md`; the generator and all run logs are in `work/` and `logs/`.
