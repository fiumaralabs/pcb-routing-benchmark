# SOM-C1 full-problem challenge: placement + routing

Same task for every contestant. Start from the BOM/netlist and the edge-pad requirement. No existing placement or routing may be used.

## Input: `input/` (read-only; copy it into your own workdir)

- `input/hardware/c1/`: the KiCad 10 schematic (`c1.kicad_sch` + sheets), `c1.kicad_pro` (net classes, rules), `c1-bom.csv`, `c1.net` netlist. The board file is prepared by `prep.py`: footprints parked off-board, no tracks, no zones, no outline.
- `input/hardware/lib/`: all footprints, symbols and 3D models (`fiumaralabs:` library).
- `input/docs/c1/pin-map.md`: the signal ↔ edge-pad mapping.

**Off limits:** the old routed/placed boards in git history, and any file under ~/fiumaralabs/som-wt-c1*.

## Hard requirements

1. **Module form factor:** a rectangular, castellated, solder-down module.
   - 56 castellated (half-hole) edge pads, 1.27 mm pitch, 14 per side, using footprint `J20 fiumaralabs:SOM_C1_CarrierPads_56` (it is sized for a 33 × 31 mm outline).
   - Pad numbering and nets are fixed by the schematic/pin map.
   - You may go smaller only by regenerating J20 with identical pad geometry and the same pad order (counter-clockwise from pin 1).
2. **Parts:**
   - All 78 footprints on the TOP side.
   - The bottom carries only the J20 lands (plus GND lands if you want).
   - No part may overlap the castellation keep-in (≥ 0.5 mm from the pad inner edge).
3. **Stack:**
   - 6 layers (JLC06161H-3313, 1.6 mm), as set in `c1.kicad_pro`.
   - Use the project's design rules and net classes: min track/space 0.1 mm, via 0.3/0.15 mm, RF50 class on the antenna nets.
4. **RF:**
   - J1 (LTE), J2 (2.4 GHz) and J10 (GNSS) are U.FL. Keep each one's RF50 path short.
   - Antenna nets: no vias, 50 Ω grounded coplanar (≈0.199 mm track / 0.150 mm gap on F.Cu over In1 GND), with a GND reference under them.
5. **Done means:**
   - KiCad DRC `--severity-all --schematic-parity`: 0 unconnected, 0 errors, parity 0.
   - A board outline on Edge.Cuts.
   - GND zones allowed and encouraged.

## Scoring (identical for all, by the organiser)

1. Completion: unconnected (of the ratsnest count).
2. DRC errors.
3. Board area.
4. Vias and track length.
5. RF checks (antenna nets: via count, length, width).
6. Decoupling distance: each cap to its IC power pin (median mm).
7. Wall-clock and cost.
8. A visual verdict.

## Time and budget

- Up to 3 hours wall-clock per contestant.
- heyPCB spend capped at $5.

## Recording (for the comparison video)

Save frames during the run under `frames/`:
- `NNNN.svg` via `kicad-cli pcb export svg --layers F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Silkscreen,Edge.Cuts,F.Fab --mode-single --fit-page-to-board --exclude-drawing-sheet`;
- `log.jsonl` lines `{frame, t, phase (place|route|pour), step, placed, vias, unrouted}`.

Save a frame after each placement group and each routing step: aim for 150–400 frames. Tools that return only a final board: save every intermediate board you can obtain, then reconstruct a reveal, and mark it `"reconstructed": true`.

## Deliverables in your workdir

- `out/c1.kicad_pcb` (with the project files beside it)
- `combined.png`, `top3d.png`
- `drc.json`
- `result.json` and `result.md`: numbers + a 3-line visual verdict after LOOKING at the render + what the tool could and couldn't do. If blocked, record the exact error.
