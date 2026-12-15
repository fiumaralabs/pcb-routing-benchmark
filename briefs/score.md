Score and blind-judge the fair-rerun contest. Root: /benchmark (= R). Write only under R/scoring/.

Contestants: R/runs/{codex,claude,astra}-{script,mcp}-{1,2}/ (12 boards; codex = gpt-6-astra high, claude = Claude Code default, astra = gpt-6.3-astra max). Each should have out/c1.kicad_pcb (with project files). Timing is in R/logs/<name>.start.json/.end.json. Read R/REQUIREMENTS.md.

## 1. Objective scoring

Write ONE scorer, R/scoring/score.py, run with KiCad python (/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3, pcbnew) plus kicad-cli. Apply it identically to every board. **Ignore the contestants' self-reported numbers.**

Per board, measure:
- `kicad-cli pcb drc --severity-all --schematic-parity --format json`: unconnected, errors by type, warnings by type, parity.
- Also check that the project's rule severities weren't loosened versus R/input/hardware/c1/c1.kicad_pro (list any changes). Do the same for footprints: pad geometry changed vs the input library? List any.
- Board outline size and area.
- Footprints top/bottom.
- J20 identical to the input (pad positions relative to each other, numbering, nets).
- Vias (by size), total track length, segments, length per layer, zones per layer.
- **RF:** for nets on the antenna paths (J1, J2, J10 signal pins to their source: modem/host/GNSS RF pins incl. match parts), report vias, length, widths, layers, and the % of length with GND copper directly beneath on the next layer.
- **Decoupling:** for every capacitor with one pad on GND, the distance from its non-GND pad to the nearest IC power pin on the same net. Report the median and the max.
- GND stitching: vias on GND per cm².
- Courtyard overlaps, parts within 0.5 mm of the castellations.
- Wall-clock from the logs. Status: complete (0 unconnected + 0 errors + parity 0) or not.

Write R/scoring/objective.json and objective.md.

## 2. Identical renders

For every board, create:
- combined copper PNG (same layers, colours and px/mm for all);
- per-layer PNGs;
- top3d.

Save them under R/scoring/blind/<ID>/ with RANDOM IDs (A–L, shuffled with a random seed). The mapping goes into R/scoring/mapping.secret.json. Don't put names in the images, file names or metadata. Strip text that could reveal the contestant from nothing (KiCad renders don't contain names; just make sure).

## 3. Blind judging, two independent judges

Rubric, 1–10 each with a one-line reason:
1. placement logic (functional grouping, flow, RF connectors at edges);
2. routing quality (directness, 45°, consistency, no wandering, via discipline);
3. RF (antenna path short, no vias, clean reference);
4. power/decoupling;
5. manufacturability/DFM;
6. overall.

Also produce a 1–12 ranking.

- **Judge 1:** you (Codex). Look at every board's images yourself. Don't open mapping.secret.json or R/runs before you finish judging, and write your scores first to R/scoring/judge-codex.json.
- **Judge 2:** Claude Code, run as
  `claude -p "<prompt>" --dangerously-skip-permissions --add-dir R/scoring/blind --strict-mcp-config --mcp-config R/mcp-none.json`
  The prompt contains the rubric, the requirements summary and the instruction to view only R/scoring/blind/*, and to write R/scoring/judge-claude.json. Its working dir is a fresh empty folder R/scoring/claude-judge-cwd.

Judges see only the images plus the per-ID objective numbers. Put those in R/scoring/blind/<ID>/metrics.json, keyed by ID only.

## 4. Reveal and analysis (R/scoring/RESULTS.md)

- the full table by contestant: objective metrics + both judges' scores + ranks;
- per arm: {codex,claude,astra} x {script,mcp}, with the mean and spread over the 2 runs;
- the effects: model effect (codex vs claude) and tool effect (script vs MCP), stated plainly, with how big they are relative to the run-to-run spread;
- whether the two judges agreed (rank correlation);
- an honest bottom line in 3–5 sentences: does "scripting tools beat MCP" hold? Does one model win? If n = 2 is too small to say, say so.

Also copy each contestant's frames dir count + log.jsonl status into the table (for the video later).

Print the RESULTS.md table at the end.

## Notes for scoring round v4 (these override the counts above)

- First `mv scoring scoring-v3` (keep run-meta.json: copy it into the new scoring/).
- Contestants are ALL dirs in R/runs/ (28 boards). Arms are model × toolset:
  - **models:**
    - astra = gpt-6.3-astra max;
    - codex = gpt-6-astra high;
    - claude = Claude Opus 5.5 effort medium;
    - claudemax = Claude Opus 5.5 effort max;
    - fable = Claude Fable 5.2 (claude-fable-5-2) effort max, via Claude Code;
  - **toolsets:** script, mcp, tsc (tscircuit: automatic placement + autorouter only).
- New blind shuffle with IDs A..Z then AA, AB; re-judge all 28 from scratch with both judges.
- Also report each run's tokens: Codex from ~/.codex/sessions rollouts (match the session_meta cwd to the run dir; last total_token_usage), Claude from ~/.claude/projects/<cwd with / and . replaced by -> session jsonl in the run's start/end window (sum the usage per unique assistant message id). Write them to scoring/run-meta.json for the new runs too, in the same format.
- tsc runs: verify that placement/routing really came from tscircuit (check their logs/scripts for hand coordinates or pcbnew copper edits, and flag violations). Report tsc failures plainly (e.g. DRC errors, shorts) without excusing them, but note any converter/import issue separately.
- Model-effect: 5 models. Toolset-effect: 3 toolsets. Plus Claude medium vs max (effort effect).
- Note: the GPT-6 script/mcp runs used Codex CLI 0.160.1; all later Codex runs used 0.177.4.

## Notes for this scoring round (v2)

- Reuse the scorer from R/scoring-v1/score.py (with the render and blind pipeline) and extend it to 12 boards. **Re-render and re-judge ALL 12 blind from scratch, with a new shuffle.** Don't reuse the v1 judgments.
- The runs in R/invalid/ were organiser setup failures: a wrong MCP server, missing MCP Python deps, and a claude -p background wait. Exclude them from scoring and list them in RESULTS.md as a setup note.
- Briefs got one added sentence ("no background waits") before the reruns. The Codex runs and claude-script-1 didn't have it; mention it.
- Add a model-effect section with three models: codex (gpt-6-astra high) vs claude vs astra (gpt-6.3-astra, reasoning max).
