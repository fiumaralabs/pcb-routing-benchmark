# Try a different workflow

The original round is a snapshot. Please do not overwrite the entries or add trials to `runs/`: the historical scorer assumes exactly 28 directories. Propose a separate `experiments/<name>/` or link a public implementation in an issue. A native tscircuit reference workflow would be especially useful.

1. Start with the unplaced [input](input/hardware/c1/) or provide a deterministic converter. Show a pin/pad/net comparison (including J20), outline, stack, keepouts and copper rules. No placement hints derived from the published solutions. Existing results are public, so label these follow-ups, not fresh blind trials.
2. Pin tool versions and solver presets. Include the prompt, code, seeds, instructions, human inputs, hardware, time budget, start/stop definition and attempts including failures. Do not include private logs, credentials or other people's files.
3. For an equal-control comparison either allow all agents to specify placement and copper explicitly, or prohibit it for all. Separate agent-plus-tools tests from pure solver tests. Use the same model, effort and number of repeats across conditions.
4. Provide native outputs and native checks first. If also exporting, keep the pre-export geometry and report conversion time, changes and KiCad checks separately. Distinguish opens, shorts, clearances, RF constraints, rule parity and actual measurements. Tell us which stages used the stock routing pipeline versus a custom adapter.
5. For a solver replay, save actual phase boundaries/events. A reconstructed animation must say so. No fabrication claims without test evidence.

Report a reproduction mismatch with the run ID, KiCad version, platform, exact command and the differing result. Avoid disclosing local paths or account identifiers. Contributions should be yours to publish under the relevant terms in [NOTICE](NOTICE).
