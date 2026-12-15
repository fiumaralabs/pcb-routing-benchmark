# Reproducing the SOM-C1 solve

Run from the workdir with the contest installation of Bun, the preinstalled tscircuit packages, and KiCad 10.0.5. The local `node_modules` link points to the supplied tool directory. The `kp` wrapper runs KiCad's Python with the supplied dependencies and sends diagnostics to a log. The project needs the input library one level above `out/`. The packaged copy contains that library.

## Inputs and selection

`hardware/c1/` contains the parked template and original project. `design.json` holds the converted geometry, connectivity and original pad declarations. To regenerate it, run `./kp code/extract.py`. The placement search used weighted pad connections, package groups, courtyard gaps, packing order and alternate automatic rotations. `code/settings.json` contains the selected parameters. No component locations are inputs except the fixed J20 origin. In later packing phases the previous solver output becomes static.

## End-to-end replay

```sh
mkdir -p tmp logs
export TMPDIR="$PWD/tmp"
export PYTHONDONTWRITEBYTECODE=1
python3 code/replay.py
```

The replay writes only to `tmp/replay/` and logs. It repacks with `PackSolver2`, builds the net jobs, invokes tscircuit's KRT and plane fanout solvers and checks whole candidate routes. Intermediate KiCad fills reveal remaining connectivity groups. The following passes change priorities, layer costs, local supply connections, widths and via constraints. They reuse whole accepted solver outputs as obstacles. Each new trace is another automatic solve. The copper-pour solver generates the ground masks for `ViaStitchSolver`. The last steps solve local ground returns and pack the silk labels.

The replay compares all component records, every routed point with layer, width and via dimensions, the board and zone definitions, and the labels with `tscircuit.json`. It ignores timestamps. See [the recorded comparison](../replay-check.json).

## Export and checks

```sh
./check tscircuit.json drc.json
kicad-cli pcb drc --severity-all --schematic-parity --format json -o drc.json out/c1.kicad_pcb
./kp code/audit.py tscircuit.json
bun code/validate.ts
```

`convert.py` imports the automatic placements into the parked footprints, converts the tscircuit paths and zone definitions to KiCad and assigns stable UUIDs. The board remains editable. KiCad fills the imported regions under the original project rules. `audit.py` checks the resulting board against the original template and the solver records. All via and segment counts and lengths are taken from the saved KiCad board. `bypass.json` makes the assumed capacitor-to-pin associations explicit.

## Views and recording

`code/render` exports the unfilled linework for the combined view and renders the filled board from the top. `./kp code/frames.py` reconstructs the recording from the saved solver outputs. Its timestamps refer to SVG export, with a start epoch for the original run. `python3 code/check_frames.py` validates every SVG, the log counts and the final board plot. Running these commands again overwrites the corresponding images or recording.
