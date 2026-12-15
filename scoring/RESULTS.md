# SOM-C1 placement and routing · Round 4

**Both judges ranked astra-script-1 first and astra-script-2 second.** GPT-6.3 Astra max led the five configurations on the two tools they shared, with a mean rank of 2.75 against Fable’s 8.25. Scripting’s 0.70-place lead over MCP was smaller than the typical 3-place difference between repeats, and both finished 10/10 boards. Only 3/8 tscircuit boards finished, including both Astra runs. With two attempts per arm on one design, these results support an Astra win here but no general claim that scripts beat MCP or that one model always wins.

## All 28 submissions

**23 passed.** U/E/W counts unconnected items, DRC errors and warnings. All 28 have zero schematic-parity items, a valid 33 × 31 mm outline (1,023 mm²), six copper layers and 78 top / 0 bottom footprints. Done requires zero unconnected, errors and parity items under the original project rules. Warnings and process risks are reported separately.

Each judge column gives **overall score out of 10 / rank out of 28**. Rows follow the mean of the two ranks, with names alphabetical within ties. Cap is the median matched capacitor distance. Min is wall time in minutes. OK means one valid log entry per SVG with matching frame numbers. Total includes cached input and output, and output includes reported reasoning tokens.

| Contestant | ID | Done | U/E/W | Vias | Track mm | Cap mm | Min | SVG/log | Total tokens | Output | Codex | Claude |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| astra-script-1 | L | yes | 0/0/0 | 160 | 733.4 | 1.88 | 62.4 | 207/OK | 17,720,318 | 97,938 | 9/1 | 9/1 |
| astra-script-2 | G | yes | 0/0/0 | 169 | 752.4 | 2.27 | 67.7 | 219/OK | 22,193,428 | 103,524 | 9/2 | 9/2 |
| astra-mcp-1 | D | yes | 0/0/0 | 183 | 778.5 | 2.36 | 57.9 | 260/OK | 19,191,255 | 90,037 | 9/3 | 8/5 |
| astra-mcp-2 | H | yes | 0/0/0 | 181 | 780.6 | 1.80 | 46.5 | 202/OK | 21,517,665 | 73,271 | 9/4 | 8/4 |
| astra-tsc-1 | R | yes | 0/0/0 | 166 | 771.4 | 2.07 | 69.7 | 293/OK | 27,678,446 | 117,819 | 8/8 | 9/3 |
| fable-mcp-2 | N | yes | 0/0/0 | 158 | 802.5 | 2.08 | 143.9 | 271/OK | 11,044,663 | 652,297 | 9/5 | 8/6 |
| astra-tsc-2 | B | yes | 0/0/0 | 175 | 893.0 | 2.77 | 78.9 | 352/OK | 35,248,242 | 125,558 | 8/6 | 8/9 |
| fable-script-2 | J | yes | 0/0/0 | 184 | 919.5 | 1.97 | 128.9 | 252/OK | 10,516,911 | 502,760 | 8/7 | 8/8 |
| fable-mcp-1 | I | yes | 0/0/0 | 164 | 1012.4 | 2.14 | 152.2 | 162/OK | 13,060,434 | 691,980 | 8/9 | 8/7 |
| claudemax-script-1 | U | yes | 0/0/0 | 290 | 955.9 | 2.45 | 79.0 | 219/OK | 61,788,248 | 393,959 | 8/10 | 7/10 |
| codex-mcp-1 | X | yes | 0/0/0 | 239 | 811.5 | 2.28 | 55.0 | 277/OK | 19,666,661 | 99,458 | 8/12 | 7/12 |
| fable-script-1 | AA | yes | 0/0/0 | 236 | 1091.5 | 2.42 | 134.4 | 236/OK | 7,262,277 | 532,196 | 8/13 | 7/11 |
| codex-script-2 | M | yes | 0/0/0 | 241 | 935.0 | 2.03 | 50.6 | 289/OK | 16,495,281 | 90,959 | 8/15 | 7/13 |
| codex-mcp-2 | S | yes | 0/0/0 | 203 | 894.7 | 2.20 | 59.4 | 279/OK | 15,416,097 | 116,948 | 8/14 | 6/15 |
| claudemax-script-2 | C | yes | 0/0/0 | 176 | 1201.9 | 2.14 | 103.0 | 179/OK | 49,854,784 | 332,978 | 8/11 | 5/19 |
| claude-script-1 | Q | yes | 0/0/0 | 363 | 851.2 | 2.11 | 27.3 | 252/OK | 14,086,098 | 108,671 | 8/16 | 6/16 |
| claude-mcp-1 | A | yes | 0/0/82 | 264 | 1086.9 | 3.48 | 94.4 | 160/OK | 59,122,578 | 235,794 | 7/19 | 7/14 |
| claude-script-2 | Y | yes | 0/0/0 | 390 | 1124.3 | 2.54 | 97.4 | 178/OK | 22,060,552 | 169,094 | 7/17 | 6/18 |
| claudemax-mcp-1 | W | yes | 0/0/0 | 198 | 1119.8 | 3.02 | 98.7 | 201/OK | 124,774,437 | 516,853 | 7/18 | 6/17 |
| claude-mcp-2 | AB | yes | 0/0/0 | 177 | 1136.7 | 4.29 | 81.1 | 156/OK | 40,286,635 | 171,901 | 7/20 | 5/20 |
| claudemax-mcp-2 | V | yes | 0/0/0 | 135 | 1127.4 | 2.59 | 108.9 | 154/OK | 81,511,880 | 492,721 | 7/22 | 5/21 |
| codex-script-1 | Z | yes | 0/0/0 | 275 | 1109.1 | 2.42 | 54.6 | 394/OK | 16,918,298 | 106,266 | 7/21 | 5/22 |
| codex-tsc-1 | F | yes | 0/0/130 | 205 | 1970.8 | 3.35 | 41.0 | 167/OK | 21,076,061 | 80,713 | 6/23 | 4/23 |
| codex-tsc-2 | T | no | 0/6/37 | 321 | 1730.7 | 3.51 | 180.3 | 395/OK | 80,625,264 | 373,641 | 5/24 | 3/24 |
| fable-tsc-2 | P | no | 0/1/76 | 190 | 1843.9 | 2.92 | 142.1 | 225/OK | 21,016,275 | 375,524 | 4/25 | 2/25 |
| claudemax-tsc-1 | E | no | 0/81/92 | 224 | 2093.1 | 5.02 | 97.5 | 260/OK | 79,809,352 | 327,032 | 3/26 | 2/26 |
| fable-tsc-1 | K | no | 0/82/76 | 207 | 2008.1 | 5.02 | 159.7 | 279/OK | 25,482,609 | 414,930 | 3/27 | 2/27 |
| claudemax-tsc-2 | O | no | 93/29/64 | 61 | 222.7 | 7.73 | 139.4 | 229/OK | 116,843,730 | 339,176 | 1/28 | 1/28 |

## How the judges compared

Spearman’s **ρ = 0.960** across the 28 strict rankings. They gave 13 boards the same rank and differed by 1.29 places on average. Both agreed on every position from 23 through 28. Their largest split was claudemax-script-2 (C), ranked 11th by Codex and 19th by Claude. Codex valued its 2.14 mm median and 8.50 mm worst capacitor distances. Claude penalized the 1,202 mm routing. Claude called C the longest complete board, but codex-tsc-1 was longer at 1,971 mm. The independent scores remain frozen.

The winner used the least track among completed boards (733.4 mm), no bottom signal tracks and no antenna vias. Its runner-up used 752.4 mm, with a better worst capacitor distance (6.88 vs 12.78 mm). Both had five via drill overlaps with top surface-mount lands, worth reviewing before fabrication.

## Repeatability by arm

Each numeric metric gives the **mean ± half the range**, omitting ± 0 when both runs agree. With two runs the endpoints recover those observations to rounding. Rank is the mean of the judges’ submitted ranks, lower is better. Overall averages their overall scores. Both judges have equal weight, and the six categories are shown separately below. An arm is one model and tool combination. Failed submissions stay in all summaries. A short unfinished route can skew length and via comparisons.

| Arm | Done | Rank | Overall | Opens | Errors | Vias | Track mm | RF mm | Cap mm | Min | Tokens M |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| astra-script | 2/2 | 1.50 ± 0.50 | 9.00 | 0 | 0 | 164.5 ± 4.5 | 742.9 ± 9.5 | 10.76 ± 0.02 | 2.07 ± 0.19 | 65.0 ± 2.6 | 19.96 ± 2.24 |
| astra-mcp | 2/2 | 4.00 | 8.50 | 0 | 0 | 182.0 ± 1.0 | 779.6 ± 1.0 | 12.51 ± 0.60 | 2.08 ± 0.28 | 52.2 ± 5.7 | 20.35 ± 1.16 |
| astra-tsc | 2/2 | 6.50 ± 1.00 | 8.25 ± 0.25 | 0 | 0 | 170.5 ± 4.5 | 832.2 ± 60.8 | 11.46 ± 0.68 | 2.42 ± 0.35 | 74.3 ± 4.6 | 31.46 ± 3.78 |
| fable-script | 2/2 | 9.75 ± 2.25 | 7.75 ± 0.25 | 0 | 0 | 210.0 ± 26.0 | 1005.5 ± 86.0 | 11.66 ± 0.11 | 2.19 ± 0.22 | 131.6 ± 2.8 | 8.89 ± 1.63 |
| fable-mcp | 2/2 | 6.75 ± 1.25 | 8.25 ± 0.25 | 0 | 0 | 161.0 ± 3.0 | 907.4 ± 104.9 | 9.02 ± 1.53 | 2.11 ± 0.03 | 148.0 ± 4.1 | 12.05 ± 1.01 |
| fable-tsc | 0/2 | 26.00 ± 1.00 | 2.75 ± 0.25 | 0 | 41.5 ± 40.5 | 198.5 ± 8.5 | 1926.0 ± 82.1 | 31.80 ± 11.61 | 3.97 ± 1.05 | 150.9 ± 8.8 | 23.25 ± 2.23 |
| codex-script | 2/2 | 17.75 ± 3.75 | 6.75 ± 0.75 | 0 | 0 | 258.0 ± 17.0 | 1022.1 ± 87.1 | 16.14 ± 2.18 | 2.22 ± 0.19 | 52.6 ± 2.0 | 16.71 ± 0.21 |
| codex-mcp | 2/2 | 13.25 ± 1.25 | 7.25 ± 0.25 | 0 | 0 | 221.0 ± 18.0 | 853.1 ± 41.6 | 16.69 ± 0.49 | 2.24 ± 0.04 | 57.2 ± 2.2 | 17.54 ± 2.13 |
| codex-tsc | 1/2 | 23.50 ± 0.50 | 4.50 ± 0.50 | 0 | 3.0 ± 3.0 | 263.0 ± 58.0 | 1850.8 ± 120.1 | 13.55 ± 3.34 | 3.43 ± 0.08 | 110.7 ± 69.6 | 50.85 ± 29.77 |
| claudemax-script | 2/2 | 12.50 ± 2.50 | 7.00 ± 0.50 | 0 | 0 | 233.0 ± 57.0 | 1078.9 ± 123.0 | 15.75 ± 1.93 | 2.30 ± 0.15 | 91.0 ± 12.0 | 55.82 ± 5.97 |
| claudemax-mcp | 2/2 | 19.50 ± 2.00 | 6.25 ± 0.25 | 0 | 0 | 166.5 ± 31.5 | 1123.6 ± 3.8 | 12.62 ± 0.59 | 2.80 ± 0.22 | 103.8 ± 5.1 | 103.14 ± 21.63 |
| claudemax-tsc | 0/2 | 27.00 ± 1.00 | 1.75 ± 0.75 | 46.5 ± 46.5 | 55.0 ± 26.0 | 142.5 ± 81.5 | 1157.9 ± 935.2 | 43.96 ± 3.88 | 6.38 ± 1.36 | 118.5 ± 21.0 | 98.33 ± 18.52 |
| claude-script | 2/2 | 16.75 ± 0.75 | 6.75 ± 0.25 | 0 | 0 | 376.5 ± 13.5 | 987.7 ± 136.6 | 14.27 ± 0.34 | 2.33 ± 0.22 | 62.4 ± 35.0 | 18.07 ± 3.99 |
| claude-mcp | 2/2 | 18.25 ± 1.75 | 6.50 ± 0.50 | 0 | 0 | 220.5 ± 43.5 | 1111.8 ± 24.9 | 15.04 ± 0.60 | 3.89 ± 0.40 | 87.7 ± 6.6 | 49.70 ± 9.42 |

For the following comparisons, typical spread means the median **full** difference between the two runs within each relevant arm. Across the ten script and MCP arms that is 3.00 ranks, 0.50 overall points, 35 vias, 127.6 mm of track, 0.41 mm in median capacitor distance and 9.3 minutes. These are descriptive comparisons. No assumption of paired seeds, significance test or population inference is warranted.

## Model and effort effects

All five configurations ran script and MCP twice each. These four runs per configuration give the comparable model averages below. The Opus medium × tscircuit arm was never run. Ranks always refer to the full 28, including when a subset is averaged.

| Configuration | Done | Rank | Overall | Opens | Errors | Vias | Track mm | RF mm | Cap mm | Min | Tokens M |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| astra | 4/4 | 2.75 | 8.75 | 0 | 0 | 173.2 | 761.2 | 11.63 | 2.08 | 58.6 | 20.16 |
| fable | 4/4 | 8.25 | 8.00 | 0 | 0 | 185.5 | 956.5 | 10.34 | 2.15 | 139.8 | 10.47 |
| codex | 4/4 | 15.50 | 7.00 | 0 | 0 | 239.5 | 937.6 | 16.42 | 2.23 | 54.9 | 17.12 |
| claudemax | 4/4 | 16.00 | 6.62 | 0 | 0 | 199.8 | 1101.2 | 14.18 | 2.55 | 97.4 | 79.48 |
| claude | 4/4 | 17.50 | 6.62 | 0 | 0 | 298.5 | 1049.8 | 14.66 | 3.11 | 75.1 | 33.89 |

**GPT-6.3 Astra max** led Fable max by 5.50 places, about 1.8 times the typical repeat gap, and by 0.75 overall points. It used 195.2 mm less track and finished 81.2 minutes sooner on average. Fable had the shortest average RF routing (10.34 mm), including the shortest individual RF total, 7.48 mm on fable-mcp-2. Astra also led each of the three toolsets separately by mean rank.

**GPT-6 Astra high vs Opus medium** was closer. GPT-6 averaged 15.50 vs 17.50 in rank and 7.00 vs 6.625 in overall score. Those differences are smaller than the usual repeat gaps. GPT-6 averaged 59 fewer vias, 112.2 mm less track and 20.2 fewer minutes. CLI and model settings differ, so this measures configurations together with their harnesses.

**Opus medium vs max** gave identical mean overall scores (6.625). Max improved script rank from 16.75 to 12.50 but slipped on MCP from 18.25 to 19.50. Across the two tools the 1.50-place improvement is half the typical repeat gap. Max averaged 97.4 vs 75.1 minutes and 79.48M vs 33.89M total tokens. Those extra resources yielded no consistent rank improvement.

## Tool effects

Across all five configurations, script averaged **11.65** and MCP **12.35** in rank, a difference of 0.70 places or 0.23 times the typical repeat gap. Overall means were 7.45 and 7.35. Script led for Astra, Opus medium and Opus max by 2.50, 1.50 and 7.00 places respectively. MCP led for GPT-6 and Fable by 4.50 and 3.00. MCP averaged 58.2 fewer vias, exceeding the 35-via repeat gap, but just 12.3 mm less track. Script averaged 9.3 minutes faster and a 0.40 mm shorter median capacitor distance, both near the repeat spread.

The three-way comparison uses only Astra, Fable, GPT-6 and Opus max so each tool has the same model mix.

| Tool | Done | Rank | Overall | Opens | Errors | Vias | Track mm | RF mm | Cap mm | Min | Tokens M |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| script | 8/8 | 10.38 | 7.62 | 0 | 0 | 216.4 | 962.3 | 13.58 | 2.20 | 85.1 | 25.34 |
| mcp | 8/8 | 10.88 | 7.56 | 0 | 0 | 182.6 | 915.9 | 12.71 | 2.31 | 90.3 | 38.27 |
| tsc | 3/8 | 20.75 | 4.31 | 11.6 | 24.9 | 193.6 | 1441.7 | 25.19 | 4.05 | 113.6 | 50.97 |

On those four configurations tscircuit trailed script by 10.38 places and MCP by 9.88, over four times the 2.25-place typical gap across these 12 arms. Its five failed boards account for the bottom five ranks, even though four of them had no opens. The three passing tscircuit boards were also quite different. Astra placed at mean ranks 5.5 and 7.5 while GPT-6 placed 23rd with 130 warnings. The tool comparison includes the choice of solver and how each entrant configured and converted its results.

## What failed in tscircuit

The frozen baseline check found the following failures. No score was adjusted for conversion or solver limitations.

| Run | Open | Errors | Breakdown |
| --- | ---: | ---: | ---: |
| codex-tsc-2 | 0 | 6 | 3 clearance, 3 hole clearance |
| fable-tsc-2 | 0 | 1 | SIM1_DET_N at 0.2428 mm from edge, 0.2500 required |
| claudemax-tsc-1 | 0 | 81 | 50 clearance, 26 keepout, 5 edge clearance |
| fable-tsc-1 | 0 | 82 | 59 clearance, 13 keepout, 6 edge clearance, 4 track width |
| claudemax-tsc-2 | 93 | 29 | 27 clearance, 2 shorting-item reports involving HOST_DECA and HOST_DCC |

Two submitted-project DRC runs returned different counts from the restored-project runs despite byte-identical project files. For claudemax-tsc-2 the submitted check recorded 24 errors including three shorting items, versus 29 including two on baseline. For fable-tsc-1 it recorded 85 vs 82. The counts describe reported items, which may repeat a net pair. Four [repeat checks](drc-repeats.json) per board reproduced the variation on unchanged board, schematic and project files. They returned 24–27 and 79–84 errors respectively. The cause of the variation is unresolved. Both checks failed both boards. The baseline result is used consistently, and both runs are retained in [objective.json](objective.json).

## Automatic placement and routing audit

I checked the run logs, session commands, packer inputs, routing scripts and importers for all eight tscircuit runs. I found no evidence of hand-assigned coordinates for parts other than J20 or of hand-drawn track or via fixes. Group membership, packing order, relative weights, clearance settings and retries varied. These are substantial solver configuration choices, particularly in the staged Astra runs.

[Independent geometry check](tsc-geometry.json) compared 77 movable components per board, using origins or copper pad centers as appropriate. All matched within 0.002 mm. All 17,470 segments and 1,549 vias matched saved exports under the importers’ layer, width and coordinate conventions (0.000003 mm tolerance per coordinate or dimension). This checks endpoint positions, layers, widths and via locations and sizes. It cannot certify every intermediate solver step, zone fill or net assignment. For Opus max the reference is the intermediate KiCad export, so this check begins after the initial format conversion.

| Run | Packer and router evidence | Conversion and flags |
| --- | ---: | ---: |
| astra-tsc-1 | code/pack.ts uses staged PackSolver2. code/router.ts calls tscircuit KRT and FanoutSolver. | code/convert.py serializes traces and pour regions from tscircuit.json. KiCad refills the regions. |
| astra-tsc-2 | work/place.mjs packs groups. work/rlib.mjs calls @tscircuit/krt-wasm. | work/export.py takes solution.json. The solver’s zone outlines are exported and refilled. |
| codex-tsc-1 | scripts/search-balanced.mjs and route.mjs use PackSolver2 and the capacity router, with a separate RF pass. | scripts/convert.py imports balanced8/five-ground1 after layer remapping, including solver pours and stitches. |
| codex-tsc-2 | scripts/pack-groups.mjs, route.mjs and repair-hd.mjs use native group packing, routing and repair solvers. | scripts/import.py and import-pours.py transfer the saved out/autorouter results. Six errors remain. |
| claudemax-tsc-1 | tsc/gen.ts with x0 enables pcbPack and local routing. | scripts/import_tsc.py copies the export and unions fill triangles. A local throwing stub covers the missing polygon-clipping dependency. |
| claudemax-tsc-2 | work/c1.tsx and z3p use group packing and staged capacity routing. | work/import_to_kicad.py fits exported pads and copies tracks and zones, then refills. A local polygon-clipping dependency was supplied. The submitted partial route has opens and shorts. |
| fable-tsc-1 | work/gen.mjs uses pcbPack and automatic routing. The d6 export matches. | **Copper flag.** work/import_kicad.py replaces 10 exported pour islands with three full-board GND zones. |
| fable-tsc-2 | work/gen.jsx uses automatic packing with a chosen order. The q5 export matches. | **Copper flag.** work/imp.py replaces 13 exported islands with two full-board GND zones. The KiCad fill settings were varied during selection. |

**Rule interpretation.** I treated carrying over editable tscircuit zone definitions and refilling them as conversion. Both Fable scripts instead construct rectangles from the board bounds, using the exported islands to select layers. They fill those rectangles in pcbnew at 0.10 mm clearance and minimum thickness. This goes beyond a direct geometry transfer and is a compliance concern under the ban on adding or editing copper. Both already fail DRC. I kept all runs in the comparison as requested. Fable’s first importer also uses the narrower endpoint width when a segment changes width. The source contains 0.05 mm widths, and four width violations remain after conversion. No converter issue was used to waive a failure.

**Time limit.** The logged interval for codex-tsc-2 is 10,820 seconds, 20 seconds over the three-hour limit. The logs include final packaging and process shutdown. It is the only logged overrun, and the board already fails DRC.

## Engineering checks

KiCad 10.0.5 ran `pcb drc --severity-all --schematic-parity --format json` twice on each saved board, once with the submitted project and once with the input project. The authoritative schematic was used for both, with no refill by the scorer. No project rule severity, numeric rule, custom rule, net setting or DRC exclusion changes were found. Pad geometry, netlist pad mapping and J20 relative positions, numbering and nets matched the input across all boards. The [objective report](objective.md) and [full measurements](objective.json) include DRC types, via sizes, segments, copper and zones by layer, RF by net and capacitor matches.

**Edge clearance.** There were no courtyard overlaps. Six courtyard envelopes approached within 0.5 mm of J20 copper. They were C45 on codex-script-2, C2, C3, U8 and U10 on codex-mcp-2, and J1 on claudemax-mcp-2. The tighter F.Fab and pad check still flags C45 at 0.347 mm (0.367 mm using F.Fab alone). This is a credible keep-in concern despite clean DRC. Physical tolerances require separate review. Twenty-three boards route some non-GND track on the bottom. I interpreted the underside rule as restricting component lands and show track use separately.

**RF and power.** The six measured nets span J1 to the modem, J2 through the matching network to the host, and J10 to GNSS. RF lengths sum those nets. Coverage is length-weighted over the next deeper layer’s saved GND, measured along the centerline and with a half-width margin. All 23 completed boards have no antenna vias, 0.199 mm RF width and effectively full centerline coverage. On fable-mcp-1 the full-width estimate falls to 97.18%. These geometry checks cannot verify 50 Ω, actual coplanar gap or electrical continuity. Capacitor distances use the nearest same-net IC power pin, measured pad center to pad center. Each board has 19 matches and 15 grounded capacitors without a typed IC power pin on that net. The latter are listed separately in the objective data.

**Manufacturing.** Drill hits count intersections between via holes and front SMD lands. A hit can require filling and capping, depending on the process. The count includes deliberate thermal connections. GND via density includes functional vias. Non-45 counts straight segments outside orthogonal or 45° directions with 0.001 mm tolerance. The supplemental checks were outside both judges’ evidence.

| Run | RF mm | RF vias | RF widths mm | GND center % | GND width % | Cap max mm | GND vias/cm² | Drill hits | Non-45 | Bottom non-GND mm |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| astra-script-1 | 10.78 | 0 | 0.199 | 100.00 | 100.00 | 12.78 | 8.60 | 5 | 0 | 0.0 |
| astra-script-2 | 10.74 | 0 | 0.199 | 100.00 | 100.00 | 6.88 | 10.07 | 5 | 0 | 262.0 |
| astra-mcp-1 | 13.10 | 0 | 0.199 | 100.00 | 100.00 | 13.76 | 10.46 | 0 | 0 | 197.7 |
| astra-mcp-2 | 11.91 | 0 | 0.199 | 100.00 | 100.00 | 21.85 | 10.17 | 0 | 0 | 241.2 |
| astra-tsc-1 | 10.78 | 0 | 0.199 | 100.00 | 100.00 | 12.43 | 5.57 | 40 | 1 | 254.4 |
| fable-mcp-2 | 7.48 | 0 | 0.199 | 100.00 | 100.00 | 9.24 | 4.50 | 19 | 2 | 93.0 |
| astra-tsc-2 | 12.14 | 0 | 0.199 | 100.00 | 100.00 | 12.64 | 6.65 | 0 | 0 | 210.9 |
| fable-script-2 | 11.77 | 0 | 0.199 | 100.00 | 100.00 | 16.52 | 6.94 | 51 | 20 | 0.0 |
| fable-mcp-1 | 10.55 | 0 | 0.199 | 100.00 | 97.18 | 4.80 | 5.38 | 3 | 3 | 39.5 |
| claudemax-script-1 | 13.83 | 0 | 0.199 | 100.00 | 100.00 | 16.27 | 17.40 | 100 | 2 | 0.0 |
| codex-mcp-1 | 16.20 | 0 | 0.199 | 100.00 | 100.00 | 13.34 | 12.71 | 72 | 2 | 183.0 |
| fable-script-1 | 11.55 | 0 | 0.199 | 100.00 | 100.00 | 17.38 | 12.02 | 20 | 2 | 98.2 |
| codex-script-2 | 13.96 | 0 | 0.199 | 100.00 | 100.00 | 7.80 | 6.94 | 183 | 0 | 0.0 |
| codex-mcp-2 | 17.18 | 0 | 0.199 | 100.00 | 100.00 | 5.64 | 9.09 | 55 | 1 | 267.1 |
| claudemax-script-2 | 17.68 | 0 | 0.199 | 100.00 | 100.00 | 8.50 | 4.79 | 1 | 3 | 27.2 |
| claude-script-1 | 14.61 | 0 | 0.199 | 100.00 | 100.00 | 6.67 | 21.41 | 253 | 0 | 18.3 |
| claude-mcp-1 | 14.43 | 0 | 0.199 | 100.00 | 100.00 | 17.14 | 12.51 | 2 | 28 | 73.5 |
| claude-script-2 | 13.93 | 0 | 0.199 | 100.00 | 100.00 | 13.72 | 26.59 | 50 | 33 | 0.0 |
| claudemax-mcp-1 | 13.20 | 0 | 0.199 | 100.00 | 100.00 | 12.13 | 6.65 | 1 | 16 | 131.1 |
| claude-mcp-2 | 15.64 | 0 | 0.199 | 100.00 | 100.00 | 13.63 | 4.50 | 7 | 11 | 21.0 |
| claudemax-mcp-2 | 12.03 | 0 | 0.199 | 100.00 | 100.00 | 16.67 | 2.54 | 17 | 31 | 55.5 |
| codex-script-1 | 18.32 | 0 | 0.199 | 100.00 | 100.00 | 24.82 | 11.14 | 21 | 8 | 238.0 |
| codex-tsc-1 | 16.89 | 0 | 0.199 | 100.00 | 100.00 | 19.83 | 2.54 | 0 | 2059 | 233.7 |
| codex-tsc-2 | 10.20 | 0 | 0.199 | 100.00 | 97.02 | 7.54 | 13.88 | 132 | 1086 | 273.7 |
| fable-tsc-2 | 20.19 | 2 | 0.100/0.199 | 79.72 | 74.54 | 24.01 | 2.35 | 0 | 2221 | 183.9 |
| claudemax-tsc-1 | 40.09 | 4 | 0.100/0.199 | 61.48 | 55.12 | 11.42 | 2.05 | 0 | 1337 | 212.5 |
| fable-tsc-1 | 43.40 | 6 | 0.100/0.199 | 60.52 | 58.68 | 17.74 | 1.47 | 0 | 924 | 135.2 |
| claudemax-tsc-2 | 47.84 | 2 | 0.199 | 73.21 | 70.88 | 19.99 | 0.00 | 2 | 211 | 44.5 |

## Scores by category

Each pair is **Codex / Claude**, scored 1–10. All 336 reasons and both strict rankings are in [judge-codex.json](judge-codex.json) and [judge-claude.json](judge-claude.json). Each ID links to the anonymous contact sheet.

| Run | ID | Placement | Routing | RF | Power | DFM | Overall |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| astra-script-1 | [L](blind/L/contact.png) | 9/9 | 9/9 | 9/9 | 9/8 | 9/9 | 9/9 |
| astra-script-2 | [G](blind/G/contact.png) | 9/9 | 9/9 | 9/9 | 9/8 | 9/8 | 9/9 |
| astra-mcp-1 | [D](blind/D/contact.png) | 9/8 | 9/8 | 9/9 | 9/8 | 9/8 | 9/8 |
| astra-mcp-2 | [H](blind/H/contact.png) | 9/8 | 9/9 | 9/9 | 8/7 | 9/8 | 9/8 |
| astra-tsc-1 | [R](blind/R/contact.png) | 8/9 | 8/8 | 9/9 | 8/8 | 9/8 | 8/9 |
| fable-mcp-2 | [N](blind/N/contact.png) | 8/7 | 8/8 | 10/10 | 8/8 | 9/8 | 9/8 |
| astra-tsc-2 | [B](blind/B/contact.png) | 9/9 | 8/7 | 9/9 | 8/8 | 9/8 | 8/8 |
| fable-script-2 | [J](blind/J/contact.png) | 8/7 | 8/8 | 9/9 | 8/7 | 9/8 | 8/8 |
| fable-mcp-1 | [I](blind/I/contact.png) | 8/8 | 8/7 | 8/8 | 9/9 | 9/8 | 8/8 |
| claudemax-script-1 | [U](blind/U/contact.png) | 9/8 | 8/8 | 9/9 | 8/7 | 8/7 | 8/7 |
| codex-mcp-1 | [X](blind/X/contact.png) | 8/7 | 8/7 | 8/8 | 8/7 | 8/8 | 8/7 |
| fable-script-1 | [AA](blind/AA/contact.png) | 8/7 | 7/7 | 9/9 | 8/7 | 8/8 | 8/7 |
| codex-script-2 | [M](blind/M/contact.png) | 7/7 | 7/7 | 8/8 | 9/8 | 7/6 | 8/7 |
| codex-mcp-2 | [S](blind/S/contact.png) | 7/7 | 8/8 | 8/7 | 9/8 | 7/6 | 8/6 |
| claudemax-script-2 | [C](blind/C/contact.png) | 8/6 | 7/5 | 8/7 | 9/8 | 9/8 | 8/5 |
| claude-script-1 | [Q](blind/Q/contact.png) | 8/6 | 7/6 | 8/8 | 9/8 | 6/7 | 8/6 |
| claude-mcp-1 | [A](blind/A/contact.png) | 8/7 | 7/7 | 9/8 | 7/7 | 6/6 | 7/7 |
| claude-script-2 | [Y](blind/Y/contact.png) | 7/6 | 7/5 | 8/8 | 8/7 | 8/7 | 7/6 |
| claudemax-mcp-1 | [W](blind/W/contact.png) | 7/6 | 7/6 | 8/8 | 7/7 | 8/7 | 7/6 |
| claude-mcp-2 | [AB](blind/AB/contact.png) | 7/6 | 7/6 | 8/8 | 6/6 | 8/8 | 7/5 |
| claudemax-mcp-2 | [V](blind/V/contact.png) | 7/6 | 7/6 | 9/8 | 6/6 | 6/5 | 7/5 |
| codex-script-1 | [Z](blind/Z/contact.png) | 7/5 | 6/5 | 8/7 | 7/6 | 8/7 | 7/5 |
| codex-tsc-1 | [F](blind/F/contact.png) | 6/4 | 4/2 | 9/8 | 5/5 | 5/4 | 6/4 |
| codex-tsc-2 | [T](blind/T/contact.png) | 7/4 | 4/3 | 8/8 | 6/6 | 3/3 | 5/3 |
| fable-tsc-2 | [P](blind/P/contact.png) | 5/3 | 4/2 | 4/3 | 4/5 | 4/3 | 4/2 |
| claudemax-tsc-1 | [E](blind/E/contact.png) | 4/3 | 3/2 | 3/2 | 4/4 | 2/2 | 3/2 |
| fable-tsc-1 | [K](blind/K/contact.png) | 4/3 | 3/2 | 2/2 | 3/4 | 2/2 | 3/2 |
| claudemax-tsc-2 | [O](blind/O/contact.png) | 4/3 | 1/1 | 2/2 | 2/3 | 1/1 | 1/1 |

## Video and token accounting

All 6,747 numbered SVGs are nonempty. Every log parses and the frame numbers match one-to-one, with zero invalid lines. Of those entries, 3,793 explicitly mark reconstruction. Missing flags do not establish live recording. The file count includes log.jsonl and any extra non-frame files.

| Run | Directory files | SVGs | Valid log lines | Reconstructed | Wall seconds |
| --- | ---: | ---: | ---: | ---: | ---: |
| astra-script-1 | 208 | 207 | 207 | 172 | 3744 |
| astra-script-2 | 220 | 219 | 219 | 0 | 4059 |
| astra-mcp-1 | 261 | 260 | 260 | 0 | 3474 |
| astra-mcp-2 | 203 | 202 | 202 | 0 | 2793 |
| astra-tsc-1 | 294 | 293 | 293 | 293 | 4183 |
| fable-mcp-2 | 272 | 271 | 271 | 29 | 8633 |
| astra-tsc-2 | 353 | 352 | 352 | 352 | 4734 |
| fable-script-2 | 253 | 252 | 252 | 76 | 7732 |
| fable-mcp-1 | 163 | 162 | 162 | 60 | 9130 |
| claudemax-script-1 | 220 | 219 | 219 | 171 | 4738 |
| codex-mcp-1 | 278 | 277 | 277 | 0 | 3303 |
| fable-script-1 | 237 | 236 | 236 | 105 | 8063 |
| codex-script-2 | 292 | 289 | 289 | 88 | 3036 |
| codex-mcp-2 | 280 | 279 | 279 | 2 | 3561 |
| claudemax-script-2 | 180 | 179 | 179 | 91 | 6180 |
| claude-script-1 | 253 | 252 | 252 | 234 | 1640 |
| claude-mcp-1 | 161 | 160 | 160 | 130 | 5663 |
| claude-script-2 | 179 | 178 | 178 | 178 | 5845 |
| claudemax-mcp-1 | 202 | 201 | 201 | 88 | 5920 |
| claude-mcp-2 | 157 | 156 | 156 | 129 | 4866 |
| claudemax-mcp-2 | 155 | 154 | 154 | 110 | 6536 |
| codex-script-1 | 395 | 394 | 394 | 19 | 3274 |
| codex-tsc-1 | 170 | 167 | 167 | 89 | 2463 |
| codex-tsc-2 | 397 | 395 | 395 | 384 | 10820 |
| fable-tsc-2 | 226 | 225 | 225 | 225 | 8524 |
| claudemax-tsc-1 | 261 | 260 | 260 | 260 | 5849 |
| fable-tsc-1 | 281 | 279 | 279 | 279 | 9581 |
| claudemax-tsc-2 | 230 | 229 | 229 | 229 | 8367 |

The [run metadata](run-meta.json) and [token audit](token-audit.json) cover 28 runs, totaling 1,052,268,479 tokens including caches and 7,733,998 output tokens. Codex uses the last total_token_usage from the session_meta working-directory match. Claude uses the last usage per unique assistant message ID in the logged run window, adding input, cache creation, cache read and output once. This excludes the earlier Fable outage sessions using the same directories. Recounting reproduced the saved totals. Caching, tokenization and reasoning accounting vary across providers. The organiser used flat subscriptions with zero incremental API charges. There is no comparable independent heyPCB spend ledger, so no additional cost score was inferred.

## Protocol and exclusions

The v4 shuffle reproduced from its saved seed. The 28 source board hashes, per-ID work records and redacted objective evidence matched. All 252 images decoded and all 280 blind evidence hashes matched the original [lock](blind-lock.json). The [frozen Codex hash](codex-judgment-lock.json) also matched. This resume retained that judgment and launched a fresh Claude Code process from the empty judge directory with the specified blind-only command, prompt and empty MCP config. Its [tool audit](claude-access-audit.json) records all 28 contact sheets and metrics. The judge viewed the six layers, combined copper and normalized 3D views at contact-sheet resolution, which limits fine detail. Some component bodies are absent in the supplied model library. [Both judgments](judgment-lock.json) were checked for complete rankings, score ranges and reasons. The interrupted process contributed no Claude scores.

The model labels are `astra` for GPT-6.3 Astra max, `codex` for GPT-6 Astra high, `claude` and `claudemax` for Opus 5.5 medium and max, and `fable` for Claude Fable 5.2 max. GPT-6 script and MCP used Codex CLI 0.160.1. All later Codex runs used 0.177.4. The Claude runs used Claude Code 2.1.291. The original GPT-6 script and MCP runs and claude-script-1 predated the added instruction against background waits.

All 28 current directories in `runs/` count. Earlier attempts under `invalid/` are excluded from scores, timings, tokens and frame totals. They cover the wrong MCP server, missing Python dependencies, blocked MCP setup, the Claude background wait and the old CLI’s model access issue. The three Fable second attempts died during an internet outage and were rerun. Only their replacements count.

- `astra-mcp-1.old-cli`
- `astra-mcp-2.old-cli`
- `astra-script-1.old-cli`
- `astra-script-2.old-cli`
- `claude-mcp-1.konnect-blocked`
- `claude-mcp-1.setup-fail`
- `claude-mcp-2.setup-fail`
- `claude-script-2.setup-fail`
- `fable-mcp-2.network-outage`
- `fable-script-2.network-outage`
- `fable-tsc-2.network-outage`
