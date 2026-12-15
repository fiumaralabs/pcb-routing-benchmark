"""Assemble result.json from drc.json + board metrics + run notes. Usage: result.py <run-name> <verdict.json>"""
import json
import subprocess
import sys
import time

W = "/benchmark/runs/claudemax-tsc-1"
KPY = "/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3"
run, verdict_path = sys.argv[1], sys.argv[2]
drc = json.load(open(f"{W}/drc.json"))
v = drc["violations"]
by = {}
for x in v:
    k = f"{x['type']}/{x['severity']}"
    by[k] = by.get(k, 0) + 1
m = json.loads(subprocess.run([KPY, f"{W}/scripts/metrics.py", f"{W}/out/c1.kicad_pcb"],
                              capture_output=True, text=True).stdout)
start = int(open("/tmp/claudemax-tsc-1-start").read())
tsc_log = [l for l in open(f"{W}/tsc/runs/{run}.log") if l.startswith('{"secs"')][-1]
frames = sum(1 for _ in open(f"{W}/frames/log.jsonl"))
res = {
    "contestant": "claudemax-tsc-1",
    "tool": "tscircuit 0.0.3350 (@tscircuit/core 0.0.2531 pack layout + @tscircuit/capacity-autorouter 0.0.1178), "
            "circuit-json-to-kicad 0.0.285 export, pcbnew import onto the input board",
    "final_tscircuit_run": run,
    "tscircuit_run_stats": json.loads(tsc_log),
    "drc": {
        "errors": sum(x["severity"] == "error" for x in v),
        "warnings": sum(x["severity"] == "warning" for x in v),
        "unconnected": len(drc["unconnected_items"]),
        "schematic_parity": len(drc["schematic_parity"]),
        "by_type": by,
        "command": "kicad-cli pcb drc --severity-all --schematic-parity --format json",
    },
    "board": {"outline_mm": [33.0, 31.0], "area_mm2": 1023.0, "layers": 6, "footprints": 78,
              "all_parts_top": True, "j20_pinned_at_board_centre": True},
    "routing": {"vias": m["vias"], "track_length_mm": m["track_length_mm"],
                "via_size_mm": "0.36/0.15",
                "gnd_zones": "tscircuit copper pours on F.Cu, In1.Cu, In4.Cu, B.Cu"},
    "rf": m["rf"],
    "decoupling_median_mm": m["decoupling_median_mm"],
    "decoupling_per_cap": m["decoupling"],
    "frames": {"count": frames, "reconstructed": True, "dir": "frames/"},
    "wall_clock_min": round((time.time() - start) / 60, 1),
    "cost_usd": {"heypcb": 0.0, "note": "no paid service used; LLM token cost not metered here"},
}
res["final_checks"] = json.loads(subprocess.run([KPY, f"{W}/scripts/final_checks.py", f"{W}/out/c1.kicad_pcb"],
                                                capture_output=True, text=True).stdout)
res["routing"]["gnd_zone_pieces"] = res["final_checks"]["n_zones"]
res.update(json.load(open(verdict_path)))
json.dump(res, open(f"{W}/result.json", "w"), indent=1)
print(json.dumps({k: res[k] for k in ("drc", "routing", "decoupling_median_mm", "wall_clock_min")}, indent=1))
