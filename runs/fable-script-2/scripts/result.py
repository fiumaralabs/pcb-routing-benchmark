# Write result.json / result.md from tmp/metrics.json (run metrics.py first), drc.json and frames/log.jsonl.
import pcbnew, sys, os, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
m = json.load(open(os.path.join(WD, "tmp", "metrics.json")))
d = json.load(open(os.path.join(WD, "drc.json")))
log = [json.loads(l) for l in open(os.path.join(WD, "frames", "log.jsonl"))]
b = load()
vias = [rel(t.GetPosition()) for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T]
inpad = 0
for fp in b.GetFootprints():
    if fp.GetReference()[0] in "CRL":
        for p in fp.Pads():
            bb = p.GetBoundingBox(); (x0, y0), (x1, y1) = rel(pcbnew.VECTOR2I(bb.GetLeft(), bb.GetTop())), rel(pcbnew.VECTOR2I(bb.GetRight(), bb.GetBottom()))
            inpad += sum(1 for x, y in vias if x0 <= x <= x1 and y0 <= y <= y1)
fence = int(re.search(r"\((\d+) vias\)", next(l["step"] for l in log if "via fence" in l["step"])).group(1))
ratsnest = max(l["unrouted"] for l in log if l["phase"] == "place")
errs = sum(1 for v in d["violations"] if v["severity"] == "error"); warns = len(d["violations"]) - errs
unc, par = len(d["unconnected_items"]), len(d.get("schematic_parity", []))
assert (errs, unc, par) == (0, 0, 0), (errs, unc, par)
verdict = [
    "Placement: modem centre-left with its VIN bulk caps hard against the VIN castellations, buck bottom-left, flash bottom-centre, nRF54L15 bottom-right ringed by its decoupling/crystals, GNSS top-right; each U.FL sits at the board periphery right next to its RF pin (LTE top-left, GNSS top-right, 2.4 GHz right).",
    "Routing: short F.Cu escapes, In2 mostly vertical / In4 mostly horizontal 45-degree autorouted runs; In1 GND, In3 1V8 and B.Cu GND are unbroken planes (via antipads only) and the bottom carries nothing but the J20 lands; the busiest spot is the nRF54 fan-out bottom-right.",
    "RF/DFM: three straight, via-less 0.199 mm coplanar runs over solid In1 ground, LTE with a symmetric GND via fence; DRC is completely clean (0 violations of any severity). Blemishes: {INPAD} vias left in passive pads, the BLE match nodes next to U5 are unfenced, pours connect solid (no thermal reliefs), reference designators only on F.Fab, DNP parts (GNSS, BLE U.FL chain) render as bare pads.",
]
verdict[2] = verdict[2].replace('{INPAD}', str(inpad))
could = [
    "pcbnew Python: all placement (78 parts, scripted by functional group), the critical copper (RF coplanar runs, buck loop, VIN pour, 1 GND/power via per decoupling cap, U.FL shield vias, RF via fence), zones/fills, DSN export + SES import, per-step snapshots.",
    "Freerouting 2.6.0: all 83 remaining signal nets on F.Cu/In2/In4 in 1-2.5 min per run, 0 unrouted, with planes (In1/In3/B.Cu) left untouched.",
    "kicad-cli: DRC (0 violations), the SVG frames, the 3D render.",
]
couldnt = [
    "Freerouting cannot reach castellated pads whose centres sit on the board edge: needed a temporary enlarged outline plus comb keepouts, and tracks clipped 0.5 mm inside the edge at import.",
    f"Freerouting ignores 'power' layers unless a real plane zone exists on them; its fanout stage added ~77 vias and stalled (disabled); the optimizer was not run, so signal vias ({m['vias_signal']}) and length ({m['track_length_mm']} mm) are not minimised.",
    "Freerouting necks tracks below the 0.1 mm minimum at pads (0.095, once 0.063) and does not know KiCad's hole-clearance rule: widths clamped to 0.127 at import, via land enlarged to 0.35 in the DSN only.",
    "Freerouting ignores the DSN (attach off) flag and dropped 10 signal vias into 0402/0201 pads: a script (unpad.py) moved 8 out beside the pad (F.Cu stub + inner-layer jog); 2 remain (R67.1, R91.2: no DRC-safe spot) next to 4 deliberate GND vias in the two 1206 bulk-cap pads. Those 6 rely on filled/capped via-in-pad (standard on JLC 6-layer) or accept some solder wicking.",
    "Freerouting is chaotic: adding the RF fence vias left 2-4 nets open in three runs (fence vias next to U5 walled in pins 29/30). Five fence variants were run in parallel; one fully-routed variant was discarded (via in the castellation band + 0.063 mm neck -> 2 clearance errors, 2 unconnected), the delivered one fences LTE, GNSS and the J2 end of the BLE chain only.",
    f"Trade-off recorded: reserving the fence and SIM-cap GND vias before autorouting (and moving vias out of pads) cost +{m['vias'] - 167} vias and +{round(m['track_length_mm'] - 840.5)} mm versus an earlier complete, DRC-clean run without them (167 vias, 840.5 mm; kept in tmp/good3).",
    "Freerouting returns only the final board: its 76 frames are a per-net reveal marked \"reconstructed\": true. The pcbnew API has no push-and-shove router, so nothing was hand-optimised after autorouting.",
    "kicad-cli render shows DNP parts without bodies and J20 has no 3D model. No blocking errors.",
]
r = {"contestant": "fable-script-2", "tools": ["pcbnew Python (KiCad 10.0.5)", "kicad-cli", "Freerouting 2.6.0"], "blocked": None,
     "completion": {"unconnected": unc, "ratsnest_total": ratsnest}, "drc": {"errors": errs, "warnings": warns, "unconnected": unc, "schematic_parity": par},
     "board_mm": m["board_mm"], "board_area_mm2": m["board_area_mm2"], "layers": 6, "footprints": m["footprints"], "footprints_on_bottom": m["footprints_on_bottom"],
     "vias": m["vias"], "vias_signal": m["vias_signal"], "vias_gnd_power": m["vias_gnd_power"], "via_sizes": m["via_sizes"], "vias_in_passive_pads": inpad, "rf_fence_vias": fence,
     "track_length_mm": m["track_length_mm"], "track_length_by_layer_mm": m["track_length_by_layer_mm"], "min_track_width_mm": m["min_track_width_mm"],
     "signal_tracks_on_planes": m["signal_tracks_on_planes"], "rf": m["rf"], "rf_total_length_mm": m["rf_total_length_mm"], "rf_vias": m["rf_vias"], "antenna_paths_mm": m["antenna_paths_mm"],
     "decoupling_median_mm": m["decoupling_median_mm"], "decoupling_max_mm": m["decoupling_max_mm"], "decoupling_caps": m["decoupling_caps"], "decoupling": m["decoupling"], "zones": m["zones"],
     "frames": len(log), "frames_reconstructed": sum(1 for l in log if l.get("reconstructed")), "wall_clock_min": m["wall_clock_min"], "cost_usd": 0, "heypcb_usd": 0,
     "visual_verdict": verdict, "tool_could": could, "tool_could_not": couldnt}
json.dump(r, open(os.path.join(WD, "result.json"), "w"), indent=1)
rf = "\n".join(f"| {k} | {v['length_mm']} | {'/'.join(map(str, v['widths_mm']))} | {v['vias']} | {'/'.join(v['layers'])} | {v['coplanar_gap_mm']} | {'yes' if v['in1_gnd_under_trace'] else 'NO'} |" for k, v in sorted(m["rf"].items()))
dec = ", ".join(f"{k} {v[0]} ({v[1]})" for k, v in m["decoupling"].items())
ly = m["track_length_by_layer_mm"]
open(os.path.join(WD, "result.md"), "w").write(f"""# fable-script-2: SOM-C1 place + route (pcbnew scripts + Freerouting)

Done: 0 unconnected, 0 DRC errors, parity 0 (`kicad-cli pcb drc --severity-all --schematic-parity`, see `drc.json`). Not blocked.

## Numbers

| metric | value |
|---|---|
| unconnected | {unc} of {ratsnest} ratsnest connections |
| DRC | {errs} errors, {warns} warnings, {par} parity issues |
| board | {m['board_mm'][0]} x {m['board_mm'][1]} mm = {m['board_area_mm2']} mm2 (original J20, 56 castellated pads), 6 layers |
| footprints | {m['footprints']} on top, {m['footprints_on_bottom']} on bottom (bottom: J20 lands + GND plane only) |
| vias | {m['vias']} (signal {m['vias_signal']}, GND/power {m['vias_gnd_power']} incl. {fence} RF fence), all 0.30/0.15 mm, {inpad} in passive pads |
| track length | {m['track_length_mm']} mm (F.Cu {ly['F.Cu']}, In2 {ly['In2.Cu']}, In4 {ly['In4.Cu']}; In1/In3/B.Cu 0), min width {m['min_track_width_mm']} mm |
| planes | In1 GND (RF reference), In3 VDD_HOST_1V8, B.Cu GND, plus GND fill on F.Cu/In2/In4 and a VIN pour on F.Cu; {m['signal_tracks_on_planes']} signal tracks on plane layers |
| RF | {m['rf_vias']} vias on antenna nets, {m['rf_total_length_mm']} mm RF50 copper in total; paths: {', '.join(f'{k} {v} mm' for k, v in m['antenna_paths_mm'].items())} |
| decoupling | median {m['decoupling_median_mm']} mm over {m['decoupling_caps']} caps (pad centre to nearest IC pin on the same net), max {m['decoupling_max_mm']} mm |
| frames | {len(log)} SVG frames + `frames/log.jsonl` ({sum(1 for l in log if l.get('reconstructed'))} Freerouting frames marked reconstructed) |
| wall-clock | {m['wall_clock_min']} min |
| cost | $0 (heyPCB not used) |

RF50 nets (all F.Cu, grounded coplanar over In1 GND):

| net | length mm | width mm | vias | layer | coplanar gap mm | In1 GND under trace |
|---|---|---|---|---|---|---|
{rf}

Decoupling, mm (nearest IC pin): {dec}. C26 is the SIM1_VOUT cap, placed at the SIM edge pads rather than at the modem pin.

## Visual verdict (after looking at `top3d.png` and `combined.png`)

1. {verdict[0]}
2. {verdict[1]}
3. {verdict[2]}

## What the tools could do

""" + "\n".join("- " + c for c in could) + """

## What they couldn't do / limits

""" + "\n".join("- " + c for c in couldnt) + """

## Files

`out/c1.kicad_pcb` (+ project files), `combined.png`, `top3d.png`, `drc.json`, `result.json`, `frames/`, `scripts/` (place.py, pre.py, fr_export.py, fr_run.sh, fr_import.py, pour.py, unpad.py, gndfix.py, finish.py, route_all.sh, metrics.py, result.py).
""")
print("vias in passive pads", inpad, "fence", fence, "ratsnest", ratsnest, "wall", m["wall_clock_min"])
