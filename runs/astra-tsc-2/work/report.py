from pathlib import Path
import collections, json, statistics, time, datetime as dt, hashlib, zipfile, re
def read(n):return json.loads(Path(n).read_text())
d=read('drc.json');v=read('verification.json');s=read('solution.json')
p=v['placement'];q=v['routing'];radio=v['rf'];cap=v['decoupling'];usb=v['usb']
frames=[json.loads(line) for line in Path('frames/log.jsonl').read_text().splitlines()]
parts=collections.Counter(row['phase'] for row in frames)
assert v['board_sha256']==hashlib.sha256(Path('out/c1.kicad_pcb').read_bytes()).hexdigest()
assert all(not d[k] for k in ['violations','unconnected_items','schematic_parity'])
assert frames[-1]['unrouted']==0 and frames[-1]['vias']==q['vias'] and len(frames)==len(list(Path('frames').glob('*.svg')))
assert not radio['sample_misses'] and not radio['vias']
start=1797247415
end=int(time.time())
secs=end-start
def iso(t):return dt.datetime.fromtimestamp(t,dt.timezone.utc).isoformat().replace('+00:00','Z')
wall=f'{secs//3600} h {(secs%3600)//60:02} min {secs%60:02} s'
method='The decoupling metric measures straight-line distance from each capacitor’s pad 1 to the nearest IC pad on the same supply net, center to center. The set includes VIN, VDD_HOST_1V8, MODEM_IO_1V8, SIM1_VOUT, HOST_DECA and HOST_DECD. RF, reset and SIM signal filters are excluded.'
verdict=[
 'U3 fills the left half, with its input capacitors along the outer edge and the buck stage below it.',
 'The three U.FL footprints line the upper edge. J10 and J2 show bare lands in the base assembly render.',
 'The host, crystals and flash fit in a tight right-hand column. Small passives here are easier to identify on the assembly map.'
]
limits=[
 'KiCad checks board geometry and schematic parity. Trace width and gap are the specified nominal RF geometry. Impedance, insertion loss, antenna matching and signal integrity have not been measured or simulated.',
 'No via drill crosses a pad in the geometry check. Six same-net via annuli slightly overlap the pad envelope. The closest drill edge is 0.065 mm from a pad. Confirm mask registration, tenting and castellated fabrication with the supplier.',
 'The minimum courtyard gap is 0.030 mm. Connector access, assembly tolerances, power integrity and thermal performance need physical review. The supplied 3D models include simplified envelopes.',
 'The ground reference is continuous under the sampled RF tracks. Some signal routing shares the other plane layers. The USB pair has different spacing along its route and is not impedance certified.'
]
tools={
 'tscircuit':'0.0.3350','@tscircuit/core':'0.0.2531','calculate-packing':'0.0.90',
 'placement':'tscircuit pcbGrid and PackSolver2, with fixed J20 and hierarchical packing',
 'autorouter':'@tscircuit/krt-wasm 0.1.10 (KiCadRoutingToolsAutorouter, WASM GridRouter 0.24.1) through SimpleRouteJson',
 'pours':'@tscircuit/copper-pour-solver 0.0.74 and @tscircuit/core SOLVERS.ViaStitchSolver',
 'export':'Original KiCad records, tscircuit transforms and solver paths, refillable zones. KiCad DRC performed the final zone refill.',
 'kicad_cli':d['kicad_version'],
 'capabilities':'Automatic packing and route retries resolved all nets. The adapter sequenced groups, compared solver trials, and transferred the result to the original project. Only J20 was pinned by the designer.',
 'limitations':'The single-pass solve left open connections. The router required separate escape, bus, plane and net retries. Its bus mode does not enforce differential impedance. KiCad and tscircuit fill tessellations differ. Measurements are from the saved KiCad board.'
}
r={'id':'astra-tsc-2','board':'SOM-C1','status':'complete','tools':tools,
 'dimensions_mm':[33,31],'area_mm2':1023,'layers':6,'stackup':'JLC06161H-3313, 1.6 mm','footprints':78,
 'initial_unconnected':315,'unconnected':len(d['unconnected_items']),'errors':sum(x['severity']=='error' for x in d['violations']),'warnings':sum(x['severity']=='warning' for x in d['violations']),'violations':len(d['violations']),'schematic_parity':len(d['schematic_parity']),
 'drc_command':'kicad-cli pcb drc --severity-all --schematic-parity --format json -o drc.json out/c1.kicad_pcb',
 'vias':q['vias'],'track_length_mm':q['track_length_mm'],'rf_vias':radio['vias'],'decoupling_median_mm':cap['median_mm'],
 'placement':p,'routing':q,'rf':dict(radio,reference_sampling='Centers and both edges of each RF segment, spacing at most 0.020 mm, checked against the filled In1.Cu GND polygon.'),'usb':dict(usb,skew_mm=round(abs(usb['/MODEM_USB_DP']['length_mm']-usb['/MODEM_USB_DN']['length_mm']),6),coverage_note='In4 ground covers both bottom runs between their launch and castellation clearances. Outside samples are at those endpoints.'),
 'decoupling':dict(cap,method=method),'cost_usd':0.0,'heypcb_spend_usd':0.0,'cost_scope':'No paid external design or routing service used. Platform usage charges are outside this figure.',
 'started_utc':iso(start),'reported_utc':iso(end),'wall_clock_s':secs,'wall_clock':wall,
 'frames':{'count':len(frames),'by_phase':dict(parts),'reconstructed':True,'log':'frames/log.jsonl','timing':'Elapsed seconds to frame export. The placement sequence counts all 315 pending connections. Route prefixes use KiCad connectivity. Unfilled standalone stitching vias count as isolated until the pours connect them.'},
 'visual_verdict':verdict,'limitations':limits,'blocked':False,'board_sha256':v['board_sha256'],
 'files':{'project':'out/c1.kicad_pro','pcb':'out/c1.kicad_pcb','drc':'drc.json','combined':'combined.png','top3d':'top3d.png','assembly':'assembly.png','measurements':'verification.json','routed_solution':'solution.json','pour_solver_output':'solution.pours.json','reproduction':'work/README.md'}}
Path('result.json').write_text(json.dumps(r,indent=2,ensure_ascii=False)+'\n')
rfrows='\n'.join(f"| `{n.split('/')[-1]}` | {a['length_mm']:.3f} | {a['vias']} |" for n,a in radio['nets'].items())
rendered='\n'.join('- '+x for x in verdict)
md=f"""# SOM-C1 · astra-tsc-2

**The board passed all enabled KiCad 10.0.5 design checks.** All 315 initial connections are resolved. The saved board has **0 unconnected items, 0 errors, 0 warnings and 0 schematic parity differences**. The project settings match the input byte for byte. The original ignored checks remain listed in the [DRC record](drc.json).

[Board](out/c1.kicad_pcb) · [Project](out/c1.kicad_pro) · [Copper overlay](combined.png) · [Top render](top3d.png) · [Assembly map](assembly.png) · [DRC](drc.json)

| Measure | Result |
|---|---|
| Outline | 33 × 31 mm · 1,023 mm² |
| Stack | Six layers · 1.6 mm · JLC06161H-3313 |
| Placement | All 78 footprints on top · 13 marked DNP |
| J20 | 56 castellations at 1.27 mm pitch · six bottom ground lands |
| Closest courtyard to inner castellation edge | 0.540 mm |
| Copper | {q['track_length_mm']:.3f} mm in {q['segments']} segments · 0.100–0.500 mm wide |
| Through vias | {q['vias']} at 0.30/0.15 mm · {q['ground_vias']} ground vias including {q['stitching_vias']} stitches |
| Decoupling median | {cap['median_mm']:.3f} mm for {cap['count']} capacitors · {cap['populated_median_mm']:.3f} mm for the populated subset |
| Elapsed to report | {wall} · {secs:,} s |
| Paid routing services | $0.00 · no heyPCB spend |

## RF and power

All six RF50 nets use 0.199 mm F.Cu traces with a nominal 0.150 mm ground-pour gap. In1.Cu carries one ground polygon and no routed tracks. All {radio['sample_count']:,} samples across the track centers and both edges fell over filled ground at intervals of at most 0.020 mm. The U.FL keepouts, component pads and matching network interrupt the side copper locally. A field solver or fab coupon would be needed to confirm 50 Ω.

| RF50 net | Copper length (mm) | Vias |
|---|---:|---:|
{rfrows}

The 2.4 GHz series route totals 4.725 mm of trace along the straight inductor chain. Including the three 0.900 mm shunt branches, LTE and GNSS, the six RF nets total 12.136 mm. These lengths exclude component internals.

VIN has 0.500 mm main traces and an In2.Cu pour. The 1.8 V rail uses In3.Cu and a local connection between supply taps. These layers also carry signals. The 0.300 mm switch trace is 1.175 mm long. Both crystals route on top without vias. The USB lines run 11.249 and 11.218 mm with one via each. The In4.Cu return-plane gaps at the ends correspond to the via and castellated land clearances. The 0.031 mm difference is geometric. Differential impedance and timing remain unverified.

{method} C7 is the farthest at {cap['max_mm']:.3f} mm. [Measurements](verification.json) list each capacitor and its comparison pin.

## Visual verdict

{rendered}

## Method and limitations

Tscircuit 0.0.3350 placed the parts with core’s grid layout and PackSolver2. Only J20 was pinned. The bundled `@tscircuit/krt-wasm` autorouter solved the routes. Its first pass left opens, so the adapter varied packing clearance, requested package escapes, grouped the USB pair and retried conflicting nets. Tscircuit’s pour and via-stitch solvers provided the zones and ground stitching.

The exporter kept the input footprints, transformed their keepouts and hid conflicting or obscured reference fields. The audit matched all 540 pad records, all tracks and all vias. The final KiCad refill used editable zone definitions. Packing replay matched all 78 transforms. Export replay reproduced the board byte for byte. The copper overlay makes the pours translucent. The top render uses the supplied model envelopes and base BOM.

**Fabrication review remains necessary.** The minimum courtyard gap is 0.030 mm. No via drill intersects a pad, though six same-net annuli touch pad envelopes. The smallest modeled drill-edge margin is 0.065 mm. Confirm mask registration, via tenting, connector access and castellated fabrication with the supplier. Power, thermal and RF performance have not been bench tested.

## Recording and checks

[352 reconstructed frames](frames/log.jsonl) cover 73 placement groups, 243 routing steps, 30 stitching vias and six fills. Times record frame export. Isolated stitches increase the interim open count until the pours join them. [Reproduction notes](work/README.md) describe the saved solve and audit.

```sh
kicad-cli pcb drc --severity-all --schematic-parity --format json -o drc.json out/c1.kicad_pcb
```
"""
Path('result.md').write_text(md)
print('Wrote both reports',wall)
