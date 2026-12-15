# PCB routing benchmark · SOM-C1

**One 33 × 31 mm six-layer module, 28 placement and routing submissions.** The starting design is a KiCad schematic, 78 parked footprints, 126 named nets, 315 unrouted connections and a fixed 56-pad castellated interface. Each agent had a three-hour brief to return a KiCad board. The submissions are unbuilt design studies.

[Full tscircuit prompt](briefs/astra-tsc-1.md) · [Common rules](REQUIREMENTS.md) · [All results](scoring/RESULTS.md) · [tscircuit adapters](#what-ran-in-the-tscircuit-group) · [Try a native workflow](CONTRIBUTING.md)

## What the result means

**This is a KiCad delivery test, not a head-to-head test of native autorouters.** We allowed the KiCad agents to choose coordinates and draw or correct copper through their tools. We required tscircuit agents to use automatic packing and autorouting, with only J20 fixed, and to convert the result back to KiCad. That excluded features of tscircuit and added conversion work. The original framing attributed too much to the autorouter.

| Workflow | Runs with no opens | Passed the KiCad gate |
| --- | ---: | ---: |
| KiCad scripts | 10/10 | 10/10 |
| KiCad MCP | 10/10 | 10/10 |
| tscircuit → KiCad | 7/8 | 3/8 |

**Pass** means no unconnected items, no DRC errors and no schematic parity issues under the input project rules. Warnings were reported separately. It does not mean every RF, mechanical, electrical or manufacturing requirement passed. The two judges were AI models, not humans. Both ranked `astra-script-1` first. With two attempts per configuration on one PCB, neither the winner nor the pass rates establish general superiority.

Five model/effort configurations used scripts and MCP; four also used tscircuit. On just the shared configurations the results were 8/8, 8/8 and 3/8. See [model IDs, effort, harness versions and usage including cached tokens](scoring/run-meta.json). The Opus medium condition did not run tscircuit. Some early runs had a different CLI version or predated a foreground-wait instruction. The [report](scoring/RESULTS.md) records failed setups, replacements, timings and scoring caveats. One failed run ended 20 seconds over the nominal limit.

## What ran in the tscircuit group

The [launcher](briefs/LAUNCH.md) sent one user message: `Read /benchmark/briefs/<run>.md and complete it fully.` The launcher substituted the actual absolute filename. In this archive `/benchmark` replaces the original local experiment root. The [eight briefs](briefs/) are identical after substituting the work directory. They did **not** prescribe KRT, one-connection calls, a particular phase order or a single adapter. The agents made different choices.

| Run | Routing entry point | Conversion | Saved output: opens / DRC errors |
| --- | --- | --- | ---: |
| [Astra 1](briefs/astra-tsc-1.md) | [KRT, fanout](runs/astra-tsc-1/code/router.ts#L148-L172) | [convert.py](runs/astra-tsc-1/code/convert.py) | 0 / 0 |
| [Astra 2](briefs/astra-tsc-2.md) | [KRT](runs/astra-tsc-2/work/rlib.mjs#L125-L136) | [export.py](runs/astra-tsc-2/work/export.py) | 0 / 0 |
| [GPT-6 1](briefs/codex-tsc-1.md) | [capacity pipeline](runs/codex-tsc-1/scripts/route.mjs) | [convert.py](runs/codex-tsc-1/scripts/convert.py) | 0 / 0 |
| [GPT-6 2](briefs/codex-tsc-2.md) | [capacity pipeline](runs/codex-tsc-2/scripts/route.mjs) | [import.py](runs/codex-tsc-2/scripts/import.py) | 0 / 6 |
| [Opus max 1](briefs/claudemax-tsc-1.md) | [board generator](runs/claudemax-tsc-1/tsc/gen.ts), [x0](runs/claudemax-tsc-1/tsc/runs/x0.json) | [import_tsc.py](runs/claudemax-tsc-1/scripts/import_tsc.py) | 0 / 81 |
| [Opus max 2](briefs/claudemax-tsc-2.md) | [board generator](runs/claudemax-tsc-2/work/c1.tsx), [z3p](runs/claudemax-tsc-2/work/runs/z3p.json) | [import_to_kicad.py](runs/claudemax-tsc-2/work/import_to_kicad.py) | 93 / 29 |
| [Fable 1](briefs/fable-tsc-1.md) | [generator](runs/fable-tsc-1/work/gen.mjs), [events](runs/fable-tsc-1/work/d6.events.jsonl) | [import_kicad.py](runs/fable-tsc-1/work/import_kicad.py) | 0 / 82 |
| [Fable 2](briefs/fable-tsc-2.md) | [generator](runs/fable-tsc-2/work/gen.jsx) | [imp.py](runs/fable-tsc-2/work/imp.py) | 0 / 1 |

Both GPT-6.3 Astra adapters sent individual connections to `@tscircuit/krt-wasm`. Both passed. They were not demonstrations of the standard full-board pipeline. The two Fable importers constructed new board-wide ground zones, a concern under the no-copper-edit rule. Neither passed. One missed a board-edge rule by 0.0072 mm. Other failures included shorts, opens, keepout and spacing errors. We did not isolate the contributions of model, solver, configuration and translation. See [the audit](scoring/RESULTS.md#automatic-placement-and-routing-audit) and [input npm lock](tools/tscircuit/package-lock.json) (tscircuit 0.0.3350, core 0.0.2531, capacity-autorouter 0.0.1178, krt-wasm 0.1.10).

## The video is a reconstruction

The [race](video-x/race.js#L287) says “Reconstructed from final layouts.” It uses elapsed run durations to scale the clock and finish times. The intermediate sequence is illustrative for **all** tools: [extract-final.py](video-x/scripts/extract-final.py#L12-L31) groups finished copper by net and follows nearby segments. [board.js](video-x/board.js#L57-L58) assigns reveal timing using segment length. It is not a recording of solver calls or phases. For example, compare the [Fable event stream](runs/fable-tsc-1/work/d6.events.jsonl) with the [reveal order](video-x/geometry-final/fable-tsc-1.json). These are different kinds of evidence. The [Fable logger](runs/fable-tsc-1/work/gen.mjs) truncated each line at 2,000 characters, so many lines in that original `.jsonl` file are incomplete JSON. Use it as a text log, not as a lossless trace.

## Recheck the archive

Use Python 3.9+ from the repository root. No AI accounts, npm installation or agent scripts are required for these checks.

```sh
python3 verify.py                  # hashes, brief consistency, frozen judge evidence
python3 verify.py --drc --jobs 2   # also requires kicad-cli 10.0.5 on PATH
python3 scoring/report.py          # regenerate the tables from the frozen measurements
```

The DRC check copies each submitted PCB into a temporary copy of the input hardware tree with its schematic, project and library. It runs `kicad-cli pcb drc --severity-all --schematic-parity --format json` on saved copper, **without refilling**, like the original baseline. Expect 23/28 passes. KiCad can return different item counts on some failing boards. The verifier reports count changes and fails on a change of pass/fail. To inspect one layout in KiCad, copy `input/hardware/` elsewhere, replace only `c1/c1.kicad_pcb` with a file from `runs/<run>/out/`, and open the copied project.

For the [export geometry audit](scoring/tsc-geometry.json) run `mkdir -p scoring/tmp` then run `scoring/check-tsc.py` with KiCad's bundled Python (requires `pcbnew` and `wx`). It compares the eight archived sources with KiCad track segments, vias and placement under each adapter's conventions. For Opus it starts at the intermediate KiCad export. This does not certify every net, pour, or solver step. The original [scorer](scoring/score.py) is provided for inspection; do not run `prepare` on the frozen archive. It assumes the original workstation and writes new evidence.

## Archive scope and provenance

- [Prepared input](input/hardware/c1/), [pin map](input/docs/c1/pin-map.md), [briefs](briefs/), [submitted layouts and agent source](runs/), [scoring brief](briefs/score.md), [blind evidence](scoring/blind/), [ranking](scoring/RESULTS.md), [video source](video-x/) and [hash manifest](manifest.json). The hash manifest distinguishes original prompt hashes from the path-normalized public files. Final PCB bytes are unchanged.
- This is a **results reproduction and inspection archive**, not a one-command rerun of AI sessions. It includes selected native intermediates and archived scripts, not every scratch attempt or dependency. Private CLI transcripts, accounts, caches, local paths and vendor documents are not distributed. Token records omit session filenames. Timing logs and frame descriptions are retained. The public report reads an index of the 6,747 original SVG names and byte counts instead of the large SVG files themselves. The race uses the included final geometry, not those SVGs.
- Agent-written scripts and reports are historical artifacts, not installation instructions. They may assume `/benchmark`, a disposable workdir, macOS tools, local services, omitted scratch files or permission to replace files. Inspect them before use; only experiment in an isolated copy without credentials. No project CI runs them. The original agent reports may differ from the organizer's frozen baseline.

[Contribute a native reference workflow](CONTRIBUTING.md) · [Software: MIT](LICENSE) · [Hardware: CERN-OHL-S-2.0](LICENSES/CERN-OHL-S-2.0.txt) · [Scope and third-party notice](NOTICE)
