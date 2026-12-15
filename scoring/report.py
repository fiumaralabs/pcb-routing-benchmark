"""Generate the v4 reveal from validated, frozen measurements and judgments."""
from pathlib import Path
import hashlib, json, statistics, itertools
from statistics import mean,median
S=Path(__file__).resolve().parent
R=S.parent
def load(p):return json.loads((S/p).read_bytes())
def write(p,data):(S/p).write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
for lock in ('judgment-lock.json','codex-judgment-lock.json','blind-lock.json'):
 for p,h in load(lock)['sha256'].items():assert hashlib.sha256((S/p).read_bytes()).hexdigest()==h
meta=load('run-meta.json')
tokens=load('token-audit.json')
obj=load('objective.json')
data=obj['contestants']
judges=[load(f'judge-{k}.json') for k in ('codex','claude')]
models='astra fable codex claudemax claude'.split()
tools=['script','mcp','tsc']
tsc=load('tsc-geometry.json')
cats='placement routing rf power dfm overall'.split()
ids=set(load('mapping.secret.json')['by_id'])
assert len(ids)==len(data)==28
assert set(tokens)==set(meta['tokens_total_incl_cached'])==set(meta['tokens_output_incl_reasoning'])==set(data)
rows={}
frame_index=load('frame-index.json')
for n,b in sorted(data.items()):
 m,t,k=n.split('-')
 i=b['id'];d=b['drc_baseline'];rt=b['routing'];fr=b['frames'];s=b['supplemental_checks']
 assert b['board']==dict(outline_valid=True,width_mm=33,height_mm=31,area_mm2=1023,copper_layers=6)
 assert b['footprints']['top']==78 and b['footprints']['bottom']==0 and b['j20']['identical_relative_positions_numbering_nets']
 assert not any(b['rules'].values()) and not b['pad_geometry_changes'] and not b['netlist_pad_mismatches'] and not d['parity']
 assert b['decoupling']['matched_count']==19 and b['decoupling']['unmatched_count']==15
 if t=='tsc':
  g=tsc[n]
  assert not any(g[v] for v in ('unmatched_source','unmatched_board','position_discrepancies')) and g['segments']==rt['segments'] and g['vias']==rt['via_count']
 ranks=[j['ranking'].index(i)+1 for j in judges]
 scores=[[j['boards'][i]['scores'][c]['score'] for c in cats] for j in judges]
 assert all(type(v)==int and 1<=v<=10 for a in scores for v in a)
 rf=b['rf']['nets'].values(); length=sum(x['length_mm'] for x in rf)
 def coverage(k):return sum(x['length_mm']*x['gnd_reference_'+k+'_pct'] for x in rf)/length
 folder=R/'runs'/n/'frames'
 logs=[json.loads(line) for line in (folder/'log.jsonl').read_text().splitlines() if line.strip()]
 # Public distribution: use the archived SVG name/byte-count index instead of shipping all frames.
 index=frame_index[n]
 files=[Path(s) for s in index]
 assert len(files)==len(logs)==fr['image_count']==fr['valid_lines'] and fr['log_exists'] and not fr['invalid_lines']
 assert sorted(int(str(e['frame']).split('.')[0]) for e in logs)==sorted(int(p.stem) for p in files) and all(index[p.name]>0 for p in files)
 total=meta['tokens_total_incl_cached'][n];out=meta['tokens_output_incl_reasoning'][n]
 assert total==tokens[n]['usage']['total_tokens'] and out==tokens[n]['usage']['output_tokens']
 rows[n]=dict(id=i,model=m,tool=t,complete=int(b['status']=='complete'),opens=d['unconnected'],errors=d['errors'],warnings=d['warnings'],parity=d['parity'],vias=rt['via_count'],track=rt['track_length_mm'],decap=b['decoupling']['median_mm'],worst=b['decoupling']['max_mm'],minutes=b['wall_clock_seconds']/60,frames=len(files),reconstructed=fr['reconstructed_lines'],log_lines=len(logs),total=total,output=out,rf=length,rfvias=sum(x['vias'] for x in rf),ref=coverage('centerline'),full=coverage('full_width'),holes=len(s['front_smd_via_drill_overlaps']),bottom=s['bottom_non_ground_track_length_mm'],ranks=ranks,scores=scores,rank=mean(ranks),overall=mean(x[-1] for x in scores),rubric=mean(sum(scores,[])))
order=sorted(rows,key=lambda n:(rows[n]['rank'],n))
def select(ms=models,ts=tools):return [r for r in rows.values() if r['model'] in ms and r['tool'] in ts]
keys='rank overall rubric opens errors warnings vias track rf rfvias decap minutes total output holes'.split()
def agg(group):
 return dict(n=len(group),complete=sum(r['complete'] for r in group),means={k:mean(r[k] for r in group) for k in keys},ranges={k:max(r[k] for r in group)-min(r[k] for r in group) for k in keys})
arms={m+'-'+t:agg(select([m],[t])) for m in models for t in tools if select([m],[t])}
assert len(arms)==14 and all(a['n']==2 for a in arms.values())
shared=tools[:2];four=models[:-1]
by_model={m:agg(select([m],shared)) for m in models}
by_tool={t:agg(select(four,[t])) for t in tools}
all_tools={t:agg(select(models,[t])) for t in tools}
def spread(ms,ts):return {k:median(arms[m+'-'+t]['ranges'][k] for m in ms for t in ts) for k in keys}
gap=spread(models,shared)
rho=1-6*sum((r['ranks'][0]-r['ranks'][1])**2 for r in rows.values())/(28*(28**2-1))
agreement=dict(spearman=rho,same_rank=sum(r['ranks'][0]==r['ranks'][1] for r in rows.values()),mean_absolute_gap=mean(abs(r['ranks'][0]-r['ranks'][1]) for r in rows.values()))
write('analysis.json',dict(contestants=rows,order=order,categories=cats,judges=['Codex','Claude'],agreement=agreement,arms=arms,models_on_script_and_mcp=by_model,tools_on_four_models=by_tool,tools_all_observed=all_tools,median_within_arm_ranges=gap,median_ranges_four_models=spread(four,tools)))
for scope in (arms,by_model,by_tool,all_tools):
 for group,v in scope.items():print(group,v['complete'],*(f"{v['means'][k]:.3f}" for k in 'rank overall rubric vias track rf decap minutes total output'.split()))
print(gap,spread(four,tools),agreement)
print('totals',[(k,sum(r[k] for r in rows.values())) for k in ('frames','reconstructed','total','output')])
print('partial RF reference',[(n,round(r['full'],3)) for n,r in rows.items() if r['full']<99.999])
def table(head,body):
 def line(v):
  assert len(v)==len(head)
  return '| '+' | '.join(map(str,v))+' |'
 return '\n'.join([line(head),line(['---']+['---:']*(len(head)-1)),*map(line,body)])
def standings(n):
 r=rows[n]
 return [n,r['id'],'yes' if r['complete'] else 'no',f"{r['opens']}/{r['errors']}/{r['warnings']}",r['vias'],f"{r['track']:.1f}",f"{r['decap']:.2f}",f"{r['minutes']:.1f}",f"{r['frames']}/OK",f"{r['total']:,}",f"{r['output']:,}",*[f"{s[-1]}/{rank}" for s,rank in zip(r['scores'],r['ranks'])]]
main=table(['Contestant','ID','Done','U/E/W','Vias','Track mm','Cap mm','Min','SVG/log','Total tokens','Output','Codex','Claude'],map(standings,order))
(S/'RESULTS-table.md').write_text(main+'\n')
sections=['# SOM-C1 placement and routing · Round 4',
"""**Both judges ranked astra-script-1 first and astra-script-2 second.** GPT-6.3 Astra max led the five configurations on the two tools they shared, with a mean rank of 2.75 against Fable’s 8.25. Scripting’s 0.70-place lead over MCP was smaller than the typical 3-place difference between repeats, and both finished 10/10 boards. Only 3/8 tscircuit boards finished, including both Astra runs. With two attempts per arm on one design, these results support an Astra win here but no general claim that scripts beat MCP or that one model always wins.""",
'## All 28 submissions',
"""**23 passed.** U/E/W counts unconnected items, DRC errors and warnings. All 28 have zero schematic-parity items, a valid 33 × 31 mm outline (1,023 mm²), six copper layers and 78 top / 0 bottom footprints. Done requires zero unconnected, errors and parity items under the original project rules. Warnings and process risks are reported separately.

Each judge column gives **overall score out of 10 / rank out of 28**. Rows follow the mean of the two ranks, with names alphabetical within ties. Cap is the median matched capacitor distance. Min is wall time in minutes. OK means one valid log entry per SVG with matching frame numbers. Total includes cached input and output, and output includes reported reasoning tokens.""",main]
sections+=['## How the judges compared',
f"""Spearman’s **ρ = {rho:.3f}** across the 28 strict rankings. They gave {agreement['same_rank']} boards the same rank and differed by {agreement['mean_absolute_gap']:.2f} places on average. Both agreed on every position from 23 through 28. Their largest split was claudemax-script-2 (C), ranked 11th by Codex and 19th by Claude. Codex valued its 2.14 mm median and 8.50 mm worst capacitor distances. Claude penalized the 1,202 mm routing. Claude called C the longest complete board, but codex-tsc-1 was longer at 1,971 mm. The independent scores remain frozen.

The winner used the least track among completed boards (733.4 mm), no bottom signal tracks and no antenna vias. Its runner-up used 752.4 mm, with a better worst capacitor distance (6.88 vs 12.78 mm). Both had five via drill overlaps with top surface-mount lands, worth reviewing before fabrication.""",
'## Repeatability by arm',
"""Each numeric metric gives the **mean ± half the range**, omitting ± 0 when both runs agree. With two runs the endpoints recover those observations to rounding. Rank is the mean of the judges’ submitted ranks, lower is better. Overall averages their overall scores. Both judges have equal weight, and the six categories are shown separately below. An arm is one model and tool combination. Failed submissions stay in all summaries. A short unfinished route can skew length and via comparisons."""] 
stats=['rank','overall','opens','errors','vias','track','rf','decap','minutes','total']
labels=['Rank','Overall','Opens','Errors','Vias','Track mm','RF mm','Cap mm','Min','Tokens M']
def group_row(label,a,show_range):
 def cell(k):
  scale=1e6 if k=='total' else 1
  digits=2 if k in ('rank','overall','rf','decap','total') else 1
  v=a['means'][k]/scale;h=a['ranges'][k]/(2*scale)
  return f'{v:.{digits}f} ± {h:.{digits}f}' if show_range and h else f'{v:.{digits}f}' if v else '0'
 return [label,f"{a['complete']}/{a['n']}",*map(cell,stats)]
def groups(first,values,show_range=False):return table([first,'Done']+labels,[group_row(k,a,show_range) for k,a in values.items()])
sections+=[groups('Arm',arms,True),
"""For the following comparisons, typical spread means the median **full** difference between the two runs within each relevant arm. Across the ten script and MCP arms that is 3.00 ranks, 0.50 overall points, 35 vias, 127.6 mm of track, 0.41 mm in median capacitor distance and 9.3 minutes. These are descriptive comparisons. No assumption of paired seeds, significance test or population inference is warranted.""",
'## Model and effort effects',
"""All five configurations ran script and MCP twice each. These four runs per configuration give the comparable model averages below. The Opus medium × tscircuit arm was never run. Ranks always refer to the full 28, including when a subset is averaged.""",groups('Configuration',by_model),
"""**GPT-6.3 Astra max** led Fable max by 5.50 places, about 1.8 times the typical repeat gap, and by 0.75 overall points. It used 195.2 mm less track and finished 81.2 minutes sooner on average. Fable had the shortest average RF routing (10.34 mm), including the shortest individual RF total, 7.48 mm on fable-mcp-2. Astra also led each of the three toolsets separately by mean rank.

**GPT-6 Astra high vs Opus medium** was closer. GPT-6 averaged 15.50 vs 17.50 in rank and 7.00 vs 6.625 in overall score. Those differences are smaller than the usual repeat gaps. GPT-6 averaged 59 fewer vias, 112.2 mm less track and 20.2 fewer minutes. CLI and model settings differ, so this measures configurations together with their harnesses.

**Opus medium vs max** gave identical mean overall scores (6.625). Max improved script rank from 16.75 to 12.50 but slipped on MCP from 18.25 to 19.50. Across the two tools the 1.50-place improvement is half the typical repeat gap. Max averaged 97.4 vs 75.1 minutes and 79.48M vs 33.89M total tokens. Those extra resources yielded no consistent rank improvement.""",
'## Tool effects',
"""Across all five configurations, script averaged **11.65** and MCP **12.35** in rank, a difference of 0.70 places or 0.23 times the typical repeat gap. Overall means were 7.45 and 7.35. Script led for Astra, Opus medium and Opus max by 2.50, 1.50 and 7.00 places respectively. MCP led for GPT-6 and Fable by 4.50 and 3.00. MCP averaged 58.2 fewer vias, exceeding the 35-via repeat gap, but just 12.3 mm less track. Script averaged 9.3 minutes faster and a 0.40 mm shorter median capacitor distance, both near the repeat spread.

The three-way comparison uses only Astra, Fable, GPT-6 and Opus max so each tool has the same model mix.""",groups('Tool',by_tool),
"""On those four configurations tscircuit trailed script by 10.38 places and MCP by 9.88, over four times the 2.25-place typical gap across these 12 arms. Its five failed boards account for the bottom five ranks, even though four of them had no opens. The three passing tscircuit boards were also quite different. Astra placed at mean ranks 5.5 and 7.5 while GPT-6 placed 23rd with 130 warnings. The tool comparison includes the choice of solver and how each entrant configured and converted its results.""",
'## What failed in tscircuit',
"""The frozen baseline check found the following failures. No score was adjusted for conversion or solver limitations.""",
table(['Run','Open','Errors','Breakdown'],[
['codex-tsc-2',0,6,'3 clearance, 3 hole clearance'],
['fable-tsc-2',0,1,'SIM1_DET_N at 0.2428 mm from edge, 0.2500 required'],
['claudemax-tsc-1',0,81,'50 clearance, 26 keepout, 5 edge clearance'],
['fable-tsc-1',0,82,'59 clearance, 13 keepout, 6 edge clearance, 4 track width'],
['claudemax-tsc-2',93,29,'27 clearance, 2 shorting-item reports involving HOST_DECA and HOST_DCC']]),
"""Two submitted-project DRC runs returned different counts from the restored-project runs despite byte-identical project files. For claudemax-tsc-2 the submitted check recorded 24 errors including three shorting items, versus 29 including two on baseline. For fable-tsc-1 it recorded 85 vs 82. The counts describe reported items, which may repeat a net pair. Four [repeat checks](drc-repeats.json) per board reproduced the variation on unchanged board, schematic and project files. They returned 24–27 and 79–84 errors respectively. The cause of the variation is unresolved. Both checks failed both boards. The baseline result is used consistently, and both runs are retained in [objective.json](objective.json)."""]
sections+=['## Automatic placement and routing audit',
"""I checked the run logs, session commands, packer inputs, routing scripts and importers for all eight tscircuit runs. I found no evidence of hand-assigned coordinates for parts other than J20 or of hand-drawn track or via fixes. Group membership, packing order, relative weights, clearance settings and retries varied. These are substantial solver configuration choices, particularly in the staged Astra runs.

[Independent geometry check](tsc-geometry.json) compared 77 movable components per board, using origins or copper pad centers as appropriate. All matched within 0.002 mm. All 17,470 segments and 1,549 vias matched saved exports under the importers’ layer, width and coordinate conventions (0.000003 mm tolerance per coordinate or dimension). This checks endpoint positions, layers, widths and via locations and sizes. It cannot certify every intermediate solver step, zone fill or net assignment. For Opus max the reference is the intermediate KiCad export, so this check begins after the initial format conversion.""",
table(['Run','Packer and router evidence','Conversion and flags'],[
['astra-tsc-1','code/pack.ts uses staged PackSolver2. code/router.ts calls tscircuit KRT and FanoutSolver.','code/convert.py serializes traces and pour regions from tscircuit.json. KiCad refills the regions.'],
['astra-tsc-2','work/place.mjs packs groups. work/rlib.mjs calls @tscircuit/krt-wasm.','work/export.py takes solution.json. The solver’s zone outlines are exported and refilled.'],
['codex-tsc-1','scripts/search-balanced.mjs and route.mjs use PackSolver2 and the capacity router, with a separate RF pass.','scripts/convert.py imports balanced8/five-ground1 after layer remapping, including solver pours and stitches.'],
['codex-tsc-2','scripts/pack-groups.mjs, route.mjs and repair-hd.mjs use native group packing, routing and repair solvers.','scripts/import.py and import-pours.py transfer the saved out/autorouter results. Six errors remain.'],
['claudemax-tsc-1','tsc/gen.ts with x0 enables pcbPack and local routing.','scripts/import_tsc.py copies the export and unions fill triangles. A local throwing stub covers the missing polygon-clipping dependency.'],
['claudemax-tsc-2','work/c1.tsx and z3p use group packing and staged capacity routing.','work/import_to_kicad.py fits exported pads and copies tracks and zones, then refills. A local polygon-clipping dependency was supplied. The submitted partial route has opens and shorts.'],
['fable-tsc-1','work/gen.mjs uses pcbPack and automatic routing. The d6 export matches.','**Copper flag.** work/import_kicad.py replaces 10 exported pour islands with three full-board GND zones.'],
['fable-tsc-2','work/gen.jsx uses automatic packing with a chosen order. The q5 export matches.','**Copper flag.** work/imp.py replaces 13 exported islands with two full-board GND zones. The KiCad fill settings were varied during selection.']]),
"""**Rule interpretation.** I treated carrying over editable tscircuit zone definitions and refilling them as conversion. Both Fable scripts instead construct rectangles from the board bounds, using the exported islands to select layers. They fill those rectangles in pcbnew at 0.10 mm clearance and minimum thickness. This goes beyond a direct geometry transfer and is a compliance concern under the ban on adding or editing copper. Both already fail DRC. I kept all runs in the comparison as requested. Fable’s first importer also uses the narrower endpoint width when a segment changes width. The source contains 0.05 mm widths, and four width violations remain after conversion. No converter issue was used to waive a failure.

**Time limit.** The logged interval for codex-tsc-2 is 10,820 seconds, 20 seconds over the three-hour limit. The logs include final packaging and process shutdown. It is the only logged overrun, and the board already fails DRC.""",
'## Engineering checks',
"""KiCad 10.0.5 ran `pcb drc --severity-all --schematic-parity --format json` twice on each saved board, once with the submitted project and once with the input project. The authoritative schematic was used for both, with no refill by the scorer. No project rule severity, numeric rule, custom rule, net setting or DRC exclusion changes were found. Pad geometry, netlist pad mapping and J20 relative positions, numbering and nets matched the input across all boards. The [objective report](objective.md) and [full measurements](objective.json) include DRC types, via sizes, segments, copper and zones by layer, RF by net and capacitor matches.

**Edge clearance.** There were no courtyard overlaps. Six courtyard envelopes approached within 0.5 mm of J20 copper. They were C45 on codex-script-2, C2, C3, U8 and U10 on codex-mcp-2, and J1 on claudemax-mcp-2. The tighter F.Fab and pad check still flags C45 at 0.347 mm (0.367 mm using F.Fab alone). This is a credible keep-in concern despite clean DRC. Physical tolerances require separate review. Twenty-three boards route some non-GND track on the bottom. I interpreted the underside rule as restricting component lands and show track use separately.

**RF and power.** The six measured nets span J1 to the modem, J2 through the matching network to the host, and J10 to GNSS. RF lengths sum those nets. Coverage is length-weighted over the next deeper layer’s saved GND, measured along the centerline and with a half-width margin. All 23 completed boards have no antenna vias, 0.199 mm RF width and effectively full centerline coverage. On fable-mcp-1 the full-width estimate falls to 97.18%. These geometry checks cannot verify 50 Ω, actual coplanar gap or electrical continuity. Capacitor distances use the nearest same-net IC power pin, measured pad center to pad center. Each board has 19 matches and 15 grounded capacitors without a typed IC power pin on that net. The latter are listed separately in the objective data.

**Manufacturing.** Drill hits count intersections between via holes and front SMD lands. A hit can require filling and capping, depending on the process. The count includes deliberate thermal connections. GND via density includes functional vias. Non-45 counts straight segments outside orthogonal or 45° directions with 0.001 mm tolerance. The supplemental checks were outside both judges’ evidence.""",
table(['Run','RF mm','RF vias','RF widths mm','GND center %','GND width %','Cap max mm','GND vias/cm²','Drill hits','Non-45','Bottom non-GND mm'],[
 [n,f"{r['rf']:.2f}",r['rfvias'],'/'.join(f'{v:.3f}' for v in sorted({w for x in data[n]['rf']['nets'].values() for w in x['widths_mm']})),f"{r['ref']:.2f}",f"{r['full']:.2f}",f"{r['worst']:.2f}",f"{data[n]['ground_stitching']['vias_per_cm2']:.2f}",r['holes'],data[n]['supplemental_checks']['non_45_degree_segments'],f"{r['bottom']:.1f}"] for n in order for r in [rows[n]]]),
'## Scores by category',
"""Each pair is **Codex / Claude**, scored 1–10. All 336 reasons and both strict rankings are in [judge-codex.json](judge-codex.json) and [judge-claude.json](judge-claude.json). Each ID links to the anonymous contact sheet.""",
table(['Run','ID','Placement','Routing','RF','Power','DFM','Overall'],[[n,f"[{r['id']}](blind/{r['id']}/contact.png)",*[f'{x}/{y}' for x,y in zip(*r['scores'])]] for n in order for r in [rows[n]]]),
'## Video and token accounting',
"""All 6,747 numbered SVGs are nonempty. Every log parses and the frame numbers match one-to-one, with zero invalid lines. Of those entries, 3,793 explicitly mark reconstruction. Missing flags do not establish live recording. The file count includes log.jsonl and any extra non-frame files.""",
table(['Run','Directory files','SVGs','Valid log lines','Reconstructed','Wall seconds'],[[n,data[n]['frames']['file_count'],r['frames'],r['log_lines'],r['reconstructed'],int(data[n]['wall_clock_seconds'])] for n in order for r in [rows[n]]]),
"""The [run metadata](run-meta.json) and [token audit](token-audit.json) cover 28 runs, totaling 1,052,268,479 tokens including caches and 7,733,998 output tokens. Codex uses the last total_token_usage from the session_meta working-directory match. Claude uses the last usage per unique assistant message ID in the logged run window, adding input, cache creation, cache read and output once. This excludes the earlier Fable outage sessions using the same directories. Recounting reproduced the saved totals. Caching, tokenization and reasoning accounting vary across providers. The organiser used flat subscriptions with zero incremental API charges. There is no comparable independent heyPCB spend ledger, so no additional cost score was inferred.""",
'## Protocol and exclusions',
"""The v4 shuffle reproduced from its saved seed. The 28 source board hashes, per-ID work records and redacted objective evidence matched. All 252 images decoded and all 280 blind evidence hashes matched the original [lock](blind-lock.json). The [frozen Codex hash](codex-judgment-lock.json) also matched. This resume retained that judgment and launched a fresh Claude Code process from the empty judge directory with the specified blind-only command, prompt and empty MCP config. Its [tool audit](claude-access-audit.json) records all 28 contact sheets and metrics. The judge viewed the six layers, combined copper and normalized 3D views at contact-sheet resolution, which limits fine detail. Some component bodies are absent in the supplied model library. [Both judgments](judgment-lock.json) were checked for complete rankings, score ranges and reasons. The interrupted process contributed no Claude scores.

The model labels are `astra` for GPT-6.3 Astra max, `codex` for GPT-6 Astra high, `claude` and `claudemax` for Opus 5.5 medium and max, and `fable` for Claude Fable 5.2 max. GPT-6 script and MCP used Codex CLI 0.160.1. All later Codex runs used 0.177.4. The Claude runs used Claude Code 2.1.291. The original GPT-6 script and MCP runs and claude-script-1 predated the added instruction against background waits.

All 28 current directories in `runs/` count. Earlier attempts under `invalid/` are excluded from scores, timings, tokens and frame totals. They cover the wrong MCP server, missing Python dependencies, blocked MCP setup, the Claude background wait and the old CLI’s model access issue. The three Fable second attempts died during an internet outage and were rerun. Only their replacements count.""",
'\n'.join('- `'+n+'`' for n in obj['excluded']['directories'])]
(S/'RESULTS.md').write_text('\n\n'.join(sections)+'\n')
