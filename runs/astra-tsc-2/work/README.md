# Reproduction notes

The submitted board, images, records and report are one directory up. This directory also retains exploratory settings, routing attempts, solver logs and the first placement sequence. Some earlier trials have opens or DRC warnings. The authoritative solve is `../solution.json`.

## Check the selected design

Run `./replay-packing` to check the selected packing parameters against the 78 exported transforms. This uses the tscircuit grid results stored in `grid.json`. Run `./replay-export` to re-export the saved routing and pour requests, run KiCad checks, and compare measurements and board hashes. Its destination is `work/out/`. The submitted project stays untouched. The scripts use the contest installation of Node packages, KiCad 10 and the bundled macOS Python interpreter. `kp` sends pcbnew diagnostics to `logs/pcbnew.log`.

The packing and export replays are deterministic checks of the chosen results. The routing search tried several strategies and used elapsed-time limits on individual retries. The saved solution preserves the selected outputs so replay does not depend on repeating those time-limited searches.

## How the selected version was generated

1. `read.py` reads footprint IDs, exact pad definitions and net assignments from the parked input. `board.mjs` translates the geometry between coordinate systems. `grid.mjs` generates automatic group layouts with tscircuit core. `place.mjs` calls the PackSolver2 implementation used by core. Four fixed rail sections represent J20 in the solver. Successive solves take earlier solver placements as fixed obstacles. The selected parameters are in `solution.o` and the selected transforms are in `solution.prefix`. `trials/bplan.json` is the chosen placement, superseding the first `placement.json` trial.
2. `rlib.mjs` supplies SimpleRouteJson to the bundled tscircuit KRT WASM autorouter. `route.mjs`, `plan.mjs`, `density.mjs`, `setup.mjs` and `bus.mjs` build the initial priority groups, package escape requests, power connections and USB bus. KRT chooses the copper paths and via sites. `validate.mjs` evaluates candidate clearance against the physical board geometry, including the three connector rule areas. Different raster steps and cost settings allow the router to retry narrow spaces. The project DRC rules never change.
3. `fabric.mjs`, `patchpass.mjs`, `bridge.mjs` and `returns.mjs` resubmit failed nets and groups in alternative orders. `smooth.mjs`, `crystal.mjs`, `common.mjs` and `qualify.mjs` compare complete router outputs for lengths, bends, vias, shared connections and supply continuity. The chosen search went through the `seed2`, `b1`, `b4seed`, `b5`, `b5d`, `b6`, `rf2`, `m1`, `m2`, `m3`, `m5` and `m7` checkpoints in `trials/`.
4. `pour.mjs` uses CopperPourPipelineSolver with the six region requests. `stitch.mjs` uses the ViaStitchSolver from tscircuit core with automatic RF and thermal coverage constraints. `rates.mjs` compares via spacing. The final set of traces, stitching vias and region requests is in the saved solution. The tscircuit pour solver output is in `../solution.pours.json`. Trace IDs are local to each solver call. The exporter uses the solve and route point indices for globally unique KiCad IDs.
5. `export.py` serializes solver results using the original footprint records. `silk.py` and `shadow.py` suppress colliding reference fields. The region requests become native KiCad zones with their original margins. The KiCad DRC refill saves their editable fills. `validate_board.py` checks the resulting geometry, original pad and rule-area identities, reference-plane samples and measurements. `corroborate.mjs` checks drill proximity and the solved copper. The project net classes and severity configuration are byte-identical to the input.
6. `frames.py` reconstructs placement groups, routing requests, stitching and zone fills. `countframe.py` reads KiCad connectivity during routing. `svg` uses the requested KiCad layers and export switches. After `./replay-export`, `mkdir -p frames && python3 frames.py all` recreates the sequence under this directory. `python3 drawings.py` uses the last SVG to generate the overlay and component key.

The KiCad top view was rendered with the following command from the submission root.

```sh
kicad-cli pcb render --width 2700 --height 2580 --zoom 0.925 --side top --background opaque --use-board-stackup-colors --quality high -o top3d.png out/c1.kicad_pcb
```
