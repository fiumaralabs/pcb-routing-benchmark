# claudemax-tsc-1: SOM-C1 placed and routed with tscircuit

Board: `out/c1.kicad_pcb`, with the project and schematic files beside it. The raw tscircuit export is
`out-tsc/final_tscircuit_export.kicad_pcb`, and the circuit source is `tsc/gen.ts` with `tsc/runs/x0.json`.

## Numbers

| Check | Result |
|---|---|
| Unconnected | **0** of 315 ratsnest connections |
| Schematic parity | **0** |
| DRC errors / warnings | **89 / 92** (`drc.json`; repeated kicad-cli runs on the same file give 82–89, because KiCad's clearance reporting is not deterministic) |
| Errors by type | 58 clearance (all the RF50 0.15 mm rule), 26 items_not_allowed (GND tracks inside the U.FL body keepouts), 5 copper-edge (GND tracks along castellations) |
| Warnings | 52 silk over copper, 24 silk overlap, 16 copper sliver |
| Outline | 33 × 31 mm (1023 mm²), 6 layers, Edge.Cuts rectangle |
| Parts | 78, all on top; J20 pinned at board centre (100, 100), 0°; minimum courtyard to castellation pad 0.658 mm (rule ≥ 0.5) |
| Vias / track | 224 vias (0.36/0.15) / 2093 mm |
| GND zones | tscircuit copper pours on F.Cu, In1, In4 and B.Cu (32 pieces) |
| Decoupling | median 6.3 mm, cap to nearest IC pin on its rail |
| Frames | 260 (`frames/NNNN.svg` + `frames/log.jsonl`): 78 place, 150 route, 32 pour; `"reconstructed": true` |
| Wall clock | 97 min (10:44–12:21), including 127 s for the final tscircuit pack and route; heyPCB $0 (not used) |

RF nets (no-via target):

| Net | Length | Vias | Width | Layers |
|---|---:|---:|---|---|
| LTE_ANT (U3 → J1) | 4.0 mm | **0** | 0.199 | F.Cu |
| GNSS_ANT (U10 → J10) | 14.6 mm | 2 | 0.100 | F.Cu, In3 |
| HOST_RF (U5 → L4) | 7.0 mm | **0** | 0.100 | F.Cu |
| RF_MATCH1 | 4.2 mm | **0** | 0.1 / 0.199 | F.Cu |
| RF_MATCH2 | 4.8 mm | 2 | 0.199 | F.Cu, B.Cu |
| BLE_UFL (→ J2) | 5.5 mm | **0** | 0.199 | F.Cu |

## Visual verdict (after looking at `combined.png` and `top3d.png`)

1. Placement is easy to follow. Modem U3 sits against the left keep-in. Host U5 and its 32 MHz crystal Y1 are top-right, with GNSS U10 and flash U8 below. LTE U.FL J1 is in the top-left corner beside U3's antenna pin, the BLE matching chain runs along the top edge, and the buck regulator and bulk caps sit along the bottom. Every part is inside the keep-in, with no courtyard overlaps. One packer artifact: the 32 kHz crystal Y2 landed bottom-left, about 20 mm from U5.
2. Routing is complete but looks machine-made. There is a dense via fan-out around U5 and U10, long diagonal runs, and signals threading under U3; most tracks are 0.1–0.127 mm. The GND floods on four layers tidy the look.
3. RF is now mostly sound, but power delivery is still weak. LTE, HOST_RF, RF_MATCH1 and BLE_UFL are short and via-free on F.Cu. RF_MATCH2 and GNSS (14.6 mm) still take 2 vias. Decoupling caps sit 1–12 mm from their pins (median 6.3 mm), and Y2's long XL traces need a manual fix before fabrication.

## How it was done

- **Circuit:** generated from the input board (`scripts/extract.py`, then `tsc/gen.ts`). Each of the 78 footprints is a tscircuit `<footprint>` with the exact KiCad pad geometry and pad numbers. U10's ball names became pin labels, L1's custom pads became polygon pads, and J20's castellations are pill plated holes plus the 6 bottom GND lands. There are 86 routed nets; RF50 traces are 0.199 mm.
- **Placement** used tscircuit's `pcbPack` (PackSolver2), and no part except J20 was given coordinates:
  - All parts sit in one subcircuit group sized 29.3 × 27.3 mm: the castellation keep-in minus a 0.35 mm courtyard inset. The pack gap is 0.8 mm, which leaves 0.1 mm between real courtyards.
  - J20 is pinned at the board centre with a token courtyard. Without it, the packer treats J20's ring of pads as one solid 35 × 33 mm block.
  - The packer always seeds its first part at the group origin, which would put the 18 mm modem dead centre and leave no room for U5. U3 sits alone in a one-part group with `pcbMarginRight=11mm`, so the packer's own seed lands it on the left.
  - The packer orders parts by pad count. The BLE matching network is therefore split into two 3-part groups (L4/C40/L5 and C41/L6/C42). They pack after the flash and before J2, which then lands on the chain.
  - The rest is fully automatic: most pads first, each part placed at the minimum squared distance to its nets.
- **Routing:** tscircuit capacity autorouter on 6 layers. Minimum track 0.1 mm, clearance 0.1 mm, vias 0.36/0.15 mm, with `routeRemaining` on. Vias are 0.36 rather than 0.30 so that the router's 0.1 mm via-to-track clearance also meets the 0.2 mm hole-clearance rule. GND pours are tscircuit `<copperpour>` elements at 0.2 mm clearance.
- **Into KiCad:** `circuit-json-to-kicad` export, then `scripts/import_tsc.py` (pcbnew) copies footprint position and rotation, tracks, vias, pours and Edge.Cuts onto the input board, keeping its own footprints and nets. Every copper pad is checked against its tscircuit pad; the maximum error is 0.0 mm. Nothing was moved or added by hand.
- **Frames** are reconstructed, because tscircuit returns only the final board. J20 and the outline appear first, then parts in the packer's order, then tracks and vias in tscircuit's output order, then pours. Times are interpolated from tscircuit's packing and autorouting events.
- **How the final run was chosen:** about 40 pack-and-route variants, each scored by KiCad DRC plus RF and decoupling metrics. The winning settings are those described above.
- **Reproduce:**
  - `cd tsc && bun gen.ts runs/x0.json runs/x0.circuit.json`
  - `scripts/pipeline.sh x0 $PWD/out/c1.kicad_pcb`
  - `scripts/render.sh` and `scripts/make_frames.sh x0`

## What tscircuit could and couldn't do

It could:
- Build a 6-layer board from exact custom footprints, including polygon pads and castellated plated holes, with J20 pinned on the board edge.
- Place 77 parts automatically inside a bounded, courtyard-aware pack.
- Autoroute all 315 connections in about 2 minutes, with short via-free routes for most RF nets once placement put them together, and pour GND copper.
- Hand off cleanly to KiCad: 0 unconnected and 0 parity differences.

It couldn't:
- **Per-net clearance.** RF50 needs 0.15 mm, but the router applies a single clearance. A global 0.125 or 0.15 mm made the router emit shorting tracks, so the RF50 clearance errors remain.
- **Enforce RF constraints.** `maxViaCount=0` on RF traces is only reported after routing. `routingPhaseIndex` and `<autoroutingphase>` for RF changed nothing. The router narrowed HOST_RF and GNSS_ANT to 0.1 mm.
- **Footprint keepouts.** tscircuit rotates a keepout's centre but not its width and height. Even rotation-proof square tiles made the router produce shorts, so the U.FL body keepouts exist only in KiCad, and GND tracks cross them.
- **Robust packing.** The packer has several limits:
  - The first part is always placed at the group origin.
  - `first_to_last` actually sorts by ascending pad count.
  - Multi-part groups collide pad by pad, so small parts can fall into gaps in LGA and QFN pad fields.
  - Asymmetric margins on a single part are applied inconsistently.
  - J20's pads cannot attract the parts that connect to them.
  - Larger functional groups (whole BLE chain, decoupling clusters, GNSS) made the greedy packer fail outright.
  - Results are sensitive: a 0.05 mm pack-gap change flipped a clean route into a shorted one.
- **Castellation edges.** The router runs GND tracks along the board edge between adjacent GND castellations.
- **Export issues.**
  - `circuit-json-to-kicad` imports `polygon-clipping`, which is missing from the preinstalled tools. A local stub in `tsc/vendor` covers it; it is only used for multi-outline boards.
  - Pour fills arrive as thousands of triangles. The importer unions them back into the same polygons, with unchanged area, so KiCad does not report islands.

Other notes:
- The silkscreen warnings come from reference designators in the dense placement. They were left as tscircuit placed them.
- No paid service was used.
