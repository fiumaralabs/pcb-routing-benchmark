# Assemble result.json from drc.json, metrics.json and frames/log.jsonl (system python3).
import json, os, sys, time, collections
WD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(WD, "drc.json")))
m = json.load(open(os.path.join(WD, "metrics.json")))
log = [json.loads(l) for l in open(os.path.join(WD, "frames", "log.jsonl"))]
t0 = float(open(os.path.join(WD, "start_time.txt")).read())
sev = collections.Counter(v["severity"] for v in d["violations"])
res = {
    "contestant": "claudemax-script-1",
    "tool": "Claude (Opus 5.5) scripts: KiCad 10.0.5 pcbnew Python API + kicad-cli + Freerouting 2.6.0 (CLI)",
    "board": "out/c1.kicad_pcb",
    "drc": {"command": "kicad-cli pcb drc --severity-all --schematic-parity --format json",
            "violations": len(d["violations"]), "errors": sev.get("error", 0), "warnings": sev.get("warning", 0),
            "unconnected": len(d["unconnected_items"]), "schematic_parity": len(d["schematic_parity"])},
    "ratsnest_start": 315,
    "board_outline_mm": [33.0, 31.0], "board_area_mm2": 1023.0,
    "layers": 6, "parts": 78, "parts_bottom": 0,
    "vias": m["vias"], "track_segments": m["track_segments"], "track_length_mm": m["track_length_mm"],
    "rf": m["rf"],
    "decoupling_median_mm": m["decoupling_median_mm"],
    "decoupling": m["decoupling"],
    "frames": {"count": len(log), "reconstructed": sum(1 for r in log if r.get("reconstructed")),
               "phases": dict(collections.Counter(r["phase"] for r in log))},
    "wall_clock_min": round((time.time() - t0) / 60, 1),
    "cost_usd": {"heypcb": 0.0, "note": "no paid services used; model tokens are billed by the organiser"},
}
json.dump(res, open(os.path.join(WD, "result.json"), "w"), indent=1)
print(json.dumps({k: res[k] for k in ("drc", "vias", "track_length_mm", "decoupling_median_mm", "frames", "wall_clock_min")}, indent=1))
