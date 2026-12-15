"""result.json + result.md from logs/metrics.json, drc.json and frames/log.jsonl (run last: stamps the wall-clock)."""
import json, os, time, collections

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
m = json.load(open(f'{W}/logs/metrics.json'))
d = json.load(open(f'{W}/drc.json'))
log = [json.loads(l) for l in open(f'{W}/frames/log.jsonl')]
sev = collections.Counter(v['severity'] for v in d['violations'])
frames = len([f for f in os.listdir(f'{W}/frames') if f.endswith('.svg')])
assert frames == len(log), (frames, len(log))
assert m['unrouted'] == 0 and not d['unconnected_items'] and not d['schematic_parity'] and not sev['error']   # the "done" gate
mins = round((time.time() - float(open(f'{W}/.start_ts').read())) / 60, 1)
rf = {k.split('/')[-1]: v for k, v in m['rf'].items()}
dec = m['decoupling']
v, t = m['vias'], m['track_mm']

verdict = [
    "Placement reads as a floor plan: modem U3 top-centre with the LTE U.FL J1 at its RF pad, GNSS BGA U10 right under its U.FL J10, "
    "2.4 GHz U.FL J2 feeding one straight vertical match chain into the nRF U5, VIN bulk caps and fat VIN bars at the left castellations, "
    "buck U1/L1 bottom-left, flash U8 beside U5; all 78 parts on top, clear of the castellations.",
    "RF and power look deliberate - three short straight coplanar feeds with ground poured tight around them, a solid In1 ground, In3 VDD "
    "with a VIN island - but the signal routing is visibly autorouted: long diagonal In2/In4 runs across the board and a congested, "
    "tangled bottom-right around U5/U8, 236 vias in total.",
    "Clean in DRC and tidy in the 3D view, yet not hand-finished: the F.Cu pour is fragmented in the dense U5 corner, the U.FL shield pads "
    "meet ground only where the pour abuts them at the footprint keep-out border, designators live on F.Fab (no silk refs), and 5 signal "
    "vias sit in U5/U10 pads.",
]
could = [
    "pcbnew Python (headless): place all 78 footprints from a coordinate table; draw exact-geometry tracks (RF coplanar feeds, VIN bars, "
    "buck node); create and fill zones; Specctra DSN export / SES import; move fields; one SVG frame per step (~0.9 s each).",
    "kicad-cli: DRC with schematic parity in ~3 s, used as the loop's oracle (violations removed by uuid from the JSON report); SVG and 3D renders.",
    "Freerouting 2.6.0: the bulk of the signal routing in 2-3.5 min per run (-mp 10), with In1/In3 declared as planes so power pins fan out with one via.",
    "Own 0.05 mm grid A* router with rip-up-and-reroute (scripts/maze.py): closed the 5 signal connections Freerouting left open, re-routing the nets it ripped.",
]
could_not = [
    "pcbnew Python has no router and no DRC call: routing primitives had to be written, every check is a kicad-cli round trip, and "
    "SWIG objects dangle after RemoveNative (save + reload needed).",
    "Freerouting did not finish: 9-10 connections incomplete per run, 0.095 mm necks below the 0.1 mm minimum, fan-out stubs on "
    "no-connect pins, no notion of KiCad hole clearance (worked around with a 0.35 mm via padstack in the DSN), and a run with -mp 40 "
    "stalled after the fan-out stage and was killed after 9 min.",
    "Freerouting returns only the final board: frames 92-196 are a reveal rebuilt from the SES net by net, marked \"reconstructed\": true.",
    "The grid router could not fit three tracks at exact 0.25 mm pitch through the 0.68 mm gap between Y2 and the bottom castellations "
    "(GPIO0_AIN0 / GPIO1_AIN1 kept ripping each other); those two tracks are laid at computed coordinates (scripts/fix_ain.py).",
    "The U.FL footprints carry an F.Cu keep-out flush with their shield pads, so no track or via may enter those pads: they are grounded "
    "by the pour abutting them, with GND vias just outside the keep-out (8 in total).",
    "No push-and-shove or length/aesthetic clean-up pass: the autorouted tracks were kept as routed.",
    "The mandated all-layer frame plot draws filled zones opaque: from frame 91 (In3 planes) the fills hide the F.Cu/In2 tracks, and from "
    "frame 220 (B.Cu pour) almost everything; combined.png (top-left, fills hidden) is the routing view.",
    "kicad-cli has no PNG plot; SVGs are rasterised with macOS qlmanage, which only makes square images - combined.png is therefore a 2x2 mosaic.",
]
weak = [
    f"{v['total']} vias ({v['gnd']} of them GND: plane fan-outs, 38 stitching, 5 RF fence, 8 at the U.FL shields, 15 in the U5/U8 exposed pads).",
    "5 signal vias in component pads (4 on U5 QFN pads, 1 on a U10 ball) and 15 GND vias in the U5/U8 exposed pads: order with filled/capped vias.",
    f"Decoupling outlier: C26 (SIM supply) sits at the carrier pads, {dec['max_mm']} mm from the modem pin; bulk caps C2/C3 are 4.7 mm from the VIN pins behind the HF caps.",
    "Board kept at the stock 33 x 31 mm J20 outline (not shrunk).",
    "Reference designators are on F.Fab only; silk keeps outlines and pin-1 marks.",
    "No 3D body in the render for U10, J2 and J10 (footprints without a model), so top3d.png shows their pads only.",
]

res = dict(
    contestant='fable-script-1', blocked=False, error=None,
    tools='KiCad 10.0.5 pcbnew Python scripts + kicad-cli + Freerouting 2.6.0 + own Python maze router; heyPCB not used',
    completion=dict(ratsnest_start=315, unconnected=len(d['unconnected_items']), routed_pct=100.0),
    drc=dict(command='kicad-cli pcb drc --severity-all --schematic-parity --format json', errors=sev['error'], warnings=sev['warning'],
             unconnected=len(d['unconnected_items']), schematic_parity=len(d['schematic_parity']), report='drc.json'),
    board=dict(width_mm=33.0, height_mm=31.0, area_mm2=1023.0, bbox_with_edge_line_mm=m['board_mm'], copper_layers=6,
               stackup='JLC06161H-3313 1.6 mm (project file unchanged)', j20='fiumaralabs:SOM_C1_CarrierPads_56 as supplied',
               footprints=m['footprints'], footprints_top=m['footprints_front']),
    vias=dict(v, in_pad=m['via_in_pad'], sizes_dia_drill_mm=m['via_sizes']),
    track_mm=dict(t, min_width=m['min_track_mm']),
    layers={'F.Cu': 'parts, signals, RF coplanar, GND pour', 'In1.Cu': 'solid GND plane', 'In2.Cu': 'signals',
            'In3.Cu': 'VDD_HOST_1V8 plane + VIN island', 'In4.Cu': 'signals', 'B.Cu': 'J20 lands, a few signals, GND pour'},
    rf=dict(nets=rf, antenna_vias=sum(x['vias'] for x in rf.values()), track_width_mm=0.199, coplanar_gap_mm=0.15,
            reference='In1.Cu solid GND (no tracks on In1)', ufl_feed_mm={'J1 LTE': rf['LTE_ANT']['length_mm'], 'J10 GNSS': rf['GNSS_ANT']['length_mm'],
                                                                         'J2 2.4GHz (last section)': rf['BLE_UFL']['length_mm']},
            chain_2g4_total_mm=round(sum(rf[k]['length_mm'] for k in ('HOST_RF', 'RF_MATCH1', 'RF_MATCH2', 'BLE_UFL')), 3)),
    decoupling=dict(definition='cap power pad centre to nearest IC (U*) pad centre on the same net; caps with one pad on GND, RF shunts and crystal loads excluded',
                    n=dec['n'], median_mm=dec['median_mm'], mean_mm=dec['mean_mm'], max_mm=dec['max_mm'], caps=dec['caps']),
    frames=dict(count=frames, reconstructed=sum(bool(r.get('reconstructed')) for r in log), log='frames/log.jsonl',
                by_phase=collections.Counter(r['phase'] for r in log)),
    wall_clock_min=mins, limit_min=180, cost_usd=dict(heypcb=0.0, note='token cost of the session is not visible from inside it'),
    deliverables=['out/c1.kicad_pcb (+ project files)', 'combined.png', 'top3d.png', 'drc.json', 'result.json', 'result.md', 'frames/NNNN.svg + frames/log.jsonl'],
    visual_verdict=verdict, tool_could=could, tool_could_not=could_not, known_weaknesses=weak)
json.dump(res, open(f'{W}/result.json', 'w'), indent=1)

row = lambda *c: '| ' + ' | '.join(str(x) for x in c) + ' |'
caps = sorted(dec['caps'].items(), key=lambda kv: kv[1]['mm'])
md = f"""# fable-script-1 - result

Scripted place and route of the C1 SOM (KiCad 10 pcbnew Python + Freerouting 2.6.0 + an own grid router). Not blocked; no error to record.

## Numbers

{row('metric', 'value')}
{row('---', '---')}
{row('Unconnected', f"{len(d['unconnected_items'])} of 315")}
{row('DRC (`--severity-all --schematic-parity`)', f"{sev['error']} errors, {sev['warning']} warnings, parity {len(d['schematic_parity'])}")}
{row('Board', '33 x 31 mm = 1023 mm2, outline on Edge.Cuts, J20 as supplied')}
{row('Footprints', f"{m['footprints_front']} of {m['footprints']} on top, bottom carries only the J20 lands")}
{row('Vias', f"{v['total']}: {v['signal']} signal, {v['power']} power, {v['gnd']} GND (0.3/0.15 mm; Power class 0.4/0.2)")}
{row('Track length', f"{t['total']} mm: F.Cu {t['F.Cu']}, In2 {t['In2.Cu']}, In4 {t['In4.Cu']}, B.Cu {t['B.Cu']}; min width {m['min_track_mm']} mm")}
{row('Decoupling distance', f"median {dec['median_mm']} mm, mean {dec['mean_mm']}, max {dec['max_mm']} ({dec['n']} caps)")}
{row('Frames', f"{frames} ({res['frames']['reconstructed']} reconstructed)")}
{row('Wall-clock', f"{mins} min of 180")}
{row('Cost', 'heyPCB $0 (not used)')}

### RF (RF50 class, all on F.Cu, 0.199 mm track, 0.15 mm gap to the GND pour, solid In1 GND underneath)

{row('net', 'length mm', 'vias', 'width mm')}
{row('---', '---', '---', '---')}
""" + '\n'.join(row(k, x['length_mm'], x['vias'], '/'.join(map(str, x['widths_mm']))) for k, x in rf.items()) + f"""

J1 (LTE) and J10 (GNSS) sit at their IC pads: one straight segment each. J2 (2.4 GHz) heads a straight match chain
U5 - L4 - L5 - L6 - J2 of {res['rf']['chain_2g4_total_mm']} mm in total, shunt caps teed off it. Antenna nets carry 0 vias.

### Decoupling (cap power pad to the nearest IC pad on the same net, mm)

""" + ', '.join(f"{k} {x['mm']} ({x['pin']})" for k, x in caps) + f"""

### Layers

""" + '\n'.join(f'- {k}: {x}' for k, x in res['layers'].items()) + """

## Visual verdict (after looking at top3d.png and combined.png)

""" + '\n'.join(f'{i}. {x}' for i, x in enumerate(verdict, 1)) + """

## What the tools could do

""" + '\n'.join('- ' + x for x in could) + """

## What they could not do

""" + '\n'.join('- ' + x for x in could_not) + """

## Known weaknesses

""" + '\n'.join('- ' + x for x in weak) + """

## How it was built

1. `scripts/place.py` - placement table by function group (frames 1-78; the table was iterated first, the frames come from its final run).
2. `scripts/route_pre.py` - RF coplanar feeds, VIN bars, buck node, In1 GND and In3 power planes, DSN export.
3. Freerouting 2.6.0, then `route_post.py` / `prune.py` (SES import, vias back to 0.3/0.15, no-connect stubs and dangling ends removed),
   `replay.py` (reconstructed reveal).
4. `scripts/maze.py` - rip-up router for the leftovers; `fix_ain.py` - two exact-pitch tracks, 0.095 mm necks widened.
5. `pour.py`, `gnd2.py`, `ep.py` - F.Cu/B.Cu GND pours, stitching, RF fence, U.FL shield grounding, exposed-pad vias.
6. `silk.py`, `fab.py` - designators to F.Fab; `views.sh`, `metrics.py`, `result.py` - images and numbers.
7. `check.py` - asserts the hard requirements on the final board: 78 parts on top, every pad and courtyard inside the castellation
   keep-in (0.5 mm from the pad inner edges; tightest part C2, flush with it), antenna nets on F.Cu at 0.199 mm with no vias.

Frames: 1-78 placement, 79-89 scripted RF/power routes, 90-91 inner planes, 92-196 Freerouting reveal (reconstructed), 197-215 rip-up
router and fixes, 216-233 pours, fence, stitching and shield grounding, 234-236 designators and exposed-pad vias.

## Files

- `out/c1.kicad_pcb` with the project beside it (`c1.kicad_pro` byte-identical to the input).
- `top3d.png` - 3D top render. `combined.png` - 2x2: routing with pours hidden, F.Cu with pour + silk + fab, In3 power planes, B.Cu.
  `combined_pours.png` - the single all-layer plot (the B.Cu pour covers most of it). `layers/` - one image per copper layer.
- `drc.json` - final DRC report. `frames/` - """ + f"""{frames} SVG frames + `log.jsonl`. `logs/`, `route/` - run logs and intermediate boards.
"""
open(f'{W}/result.md', 'w').write(md)
print('result written:', mins, 'min;', sev, frames, 'frames')
